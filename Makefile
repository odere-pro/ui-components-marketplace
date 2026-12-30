.DEFAULT_GOAL := help
SHELL := /bin/bash
UV := uv run
DEVKIT ?= $(CURDIR)/../agentic-dev-kit
PLUGIN_SRC := $(CURDIR)/plugins/astro-kit/src:$(CURDIR)/plugins/design-principles/src:$(CURDIR)/plugins/docs-kit/src:$(CURDIR)/plugins/react-kit/src:$(CURDIR)/plugins/storybook-kit/src:$(CURDIR)/plugins/svelte-kit/src
KIT := PYTHONPATH=$(PLUGIN_SRC):$(DEVKIT)/plugins/house-rules/src:$(DEVKIT)/plugins/pii-guard/src $(UV) python -m
COV_MIN ?= 85
COV_FILE_MIN ?= 80
TEST_WORKERS ?= 4

.PHONY: help setup kit fmt lint type test coverage-files lint-kit lint-sources skills-lint skill-new skill-standard pii-scan secrets validate check facts facts-astro facts-react facts-svelte evals picks tag site-facts site

help: ## List targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup: ## Install the test tools with uv
	uv sync

kit:
	@test -d $(DEVKIT)/plugins/house-rules/src || { echo "kit: clone odere-pro/agentic-dev-kit next to this repo, or set DEVKIT=<path>"; exit 1; }

fmt: ## Format and safe lint fixes
	$(UV) ruff format .
	$(UV) ruff check --fix .

lint: ## ruff check and format check
	$(UV) ruff check .
	$(UV) ruff format --check .

type: ## mypy strict
	$(UV) mypy

test: ## Offline tests with a coverage gate; no sockets
	@env -u ANTHROPIC_API_KEY -u CLAUDE_PROJECT_DIR -u PYTHONDONTWRITEBYTECODE \
	  $(UV) pytest -n $(TEST_WORKERS) --disable-socket --allow-unix-socket \
	  --cov --cov-report=term --cov-fail-under=$(COV_MIN) -q

coverage-files: kit ## Each plugin module has COV_FILE_MIN coverage; reads the data of the last make test
	@mkdir -p out
	$(UV) coverage json -q -o out/coverage.json
	$(KIT) devkit_lints.coverage_files out/coverage.json --min $(COV_FILE_MIN)

lint-kit: kit ## The lints of house-rules: code, structure, size, tests, links, drift, style, imports, front matter
	@for m in lint_code lint_structure lint_size lint_tests lint_links lint_drift lint_style lint_general lint_imports; do \
	  $(KIT) devkit_lints.$$m || exit 1; done
	$(KIT) devkit_context check

lint-sources: ## Each Storybook fact and each design principle has a source
	@PYTHONPATH=$(PLUGIN_SRC) $(UV) python -m devkit_storybook.sources
	@PYTHONPATH=$(PLUGIN_SRC) $(UV) python -m ui_principles.sources

skills-lint: kit ## Skills and eval cases are consistent and at the skill standard
	$(KIT) devkit_lints.skill_lint
	$(KIT) devkit_lints.skill_standard

skill-new: kit ## Make a skill at the skill standard: make skill-new SPEC=<spec.toml> [ARGS=--dry-run]
	$(if $(SPEC),,$(error skill-new: give SPEC=<spec.toml>))
	$(KIT) devkit_lints.skill_new --spec $(SPEC) $(ARGS)

skill-standard: kit ## Report each skill that is not at the skill standard: make skill-standard [SKILL=<plugin:name>]
	$(KIT) devkit_lints.skill_standard $(if $(SKILL),--skill $(SKILL),)

pii-scan: kit ## PII-shaped strings outside synthetic data (counts only)
	$(KIT) devkit_privacy.scan

secrets: ## gitleaks over the working tree
	@command -v gitleaks >/dev/null || { echo "secrets: gitleaks not installed, skipped"; exit 0; }; \
	gitleaks dir . --no-banner --redact

validate: ## claude plugin validate --strict on the marketplace and on each plugin
	@command -v claude >/dev/null || { echo "validate: claude CLI missing"; exit 1; }
	claude plugin validate --strict .
	@for p in plugins/*/; do claude plugin validate --strict "$$p" || exit 1; done

check: lint lint-kit lint-sources type test coverage-files skills-lint pii-scan secrets validate ## The gate before every commit

ASTRO_FACTS ?= $(CURDIR)/../ui-components-kit/packages/astro/dist/facts
ASTRO_FIXTURE := plugins/astro-kit/tests/fixtures/node_modules/@odere-pro/ui-components-kit-astro/dist/facts
ASTRO_DOCS_FIXTURE := plugins/docs-kit/tests/fixtures/node_modules/@odere-pro/ui-components-kit-astro/dist/facts
REACT_FACTS ?= $(CURDIR)/../ui-components-kit/packages/react/dist/facts
REACT_FIXTURE := plugins/react-kit/tests/fixtures/node_modules/@odere-pro/ui-components-kit-react/dist/facts
REACT_DOCS_FIXTURE := plugins/docs-kit/tests/fixtures/node_modules/@odere-pro/ui-components-kit-react/dist/facts
SVELTE_FACTS ?= $(CURDIR)/../ui-components-kit/packages/svelte/dist/facts
SVELTE_FIXTURE := plugins/svelte-kit/tests/fixtures/node_modules/@odere-pro/ui-components-kit-svelte/dist/facts
SVELTE_DOCS_FIXTURE := plugins/docs-kit/tests/fixtures/node_modules/@odere-pro/ui-components-kit-svelte/dist/facts

facts: facts-astro facts-react facts-svelte ## Copy the facts of the built component packages to the fixtures of astro-kit, react-kit, svelte-kit and docs-kit

facts-astro: ## Copy the facts of a built @odere-pro/ui-components-kit-astro: make facts-astro [ASTRO_FACTS=<path>]
	@test -f $(ASTRO_FACTS)/index.md || { echo "facts: build packages/astro in ui-components-kit first, or set ASTRO_FACTS=<path>"; exit 1; }
	@rm -rf $(ASTRO_FIXTURE) $(ASTRO_DOCS_FIXTURE)
	@cp -R $(ASTRO_FACTS) $(ASTRO_FIXTURE)
	@cp -R $(ASTRO_FACTS) $(ASTRO_DOCS_FIXTURE)

facts-react: ## Copy the facts of a built @odere-pro/ui-components-kit-react: make facts-react [REACT_FACTS=<path>]
	@test -f $(REACT_FACTS)/index.md || { echo "facts: build packages/react in ui-components-kit first, or set REACT_FACTS=<path>"; exit 1; }
	@rm -rf $(REACT_FIXTURE) $(REACT_DOCS_FIXTURE)
	@cp -R $(REACT_FACTS) $(REACT_FIXTURE)
	@cp -R $(REACT_FACTS) $(REACT_DOCS_FIXTURE)

facts-svelte: ## Copy the facts of a built @odere-pro/ui-components-kit-svelte: make facts-svelte [SVELTE_FACTS=<path>]
	@test -f $(SVELTE_FACTS)/index.md || { echo "facts: build packages/svelte in ui-components-kit first, or set SVELTE_FACTS=<path>"; exit 1; }
	@rm -rf $(SVELTE_FIXTURE) $(SVELTE_DOCS_FIXTURE)
	@cp -R $(SVELTE_FACTS) $(SVELTE_FIXTURE)
	@cp -R $(SVELTE_FACTS) $(SVELTE_DOCS_FIXTURE)

PLUGIN ?= astro-kit
TAG ?= trigger
RUNS ?= 1
MAX_USD ?= 5

evals: kit ## Opt-in, uses tokens: make evals PLUGIN=astro-kit|design-principles|docs-kit|react-kit|storybook-kit|svelte-kit|joined [TAG=trigger] [RUNS=1] [CASE=<glob>] [SCAFFOLD=1] [KEEP=1]
	@mkdir -p out/evals/$(PLUGIN)
	@for folder in plugins/*/; do name=$$(basename $$folder); \
	  $(KIT) devkit_lints.eval_copy plugins/$$name out/eval-plugins/$$name > /dev/null || exit 2; done
	@cp -R tests/evals out/eval-plugins/
	@claude plugin eval out/eval-plugins/$(filter-out joined,$(PLUGIN)) --tag $(if $(filter joined,$(PLUGIN)),joined,$(TAG)) --runs $(RUNS) --ablation none --concurrency 4 \
	  --max-cost-usd $(MAX_USD) --no-publish --trust-plugin $(if $(CASE),--case $(CASE)) \
	  $(if $(SCAFFOLD),--scaffold --allow-tools Bash Edit Write) $(if $(KEEP),--keep-temp) \
	  --output-dir out/evals/$(PLUGIN) --json out/evals/$(PLUGIN)/result.json

PICK_MODEL ?= claude-sonnet-5-6
PICK_JOBS ?= 4
PICK_OUT ?= out/picks/$(PLUGIN)
PICK_USD ?= 10

picks: kit ## Opt-in, uses tokens: which component the skills pick for the cases of the facts: make picks PLUGIN=astro-kit|react-kit|svelte-kit [RUNS=1] [CASE=<glob>] [PICK_OUT=<folder>]
	@mkdir -p $(PICK_OUT)
	@rm -f $(PICK_OUT)/result.json $(PICK_OUT)/picks.json
	@$(KIT) devkit_lints.eval_copy plugins/$(PLUGIN) out/pick-plugins/$(PLUGIN) > /dev/null
	@$(UV) python scripts/pick_evals.py write plugins/$(PLUGIN) out/pick-plugins/$(PLUGIN)
	-@claude plugin eval ./out/pick-plugins/$(PLUGIN) --tag pick --runs $(RUNS) --ablation none --concurrency $(PICK_JOBS) \
	  --model $(PICK_MODEL) --max-cost-usd $(PICK_USD) --no-publish --trust-plugin --keep-temp $(if $(CASE),--case $(CASE)) \
	  --scaffold --allow-tools Bash --output-dir $(PICK_OUT) --json $(PICK_OUT)/result.json
	@$(UV) python scripts/pick_evals.py report plugins/$(PLUGIN) $(PICK_OUT)/result.json

tag: ## Tag each plugin at its manifest version, as <plugin>--v<version>
	@for p in plugins/*/; do n=$$(basename $$p); \
	v=$$($(UV) python -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$$p.claude-plugin/plugin.json"); \
	git tag -m "$$n $$v" "$$n--v$$v" && echo "tagged $$n--v$$v"; done

site-facts: ## Write the facts of the live docs site to site/src/data from the repository files
	$(UV) python scripts/site_facts.py --root $(CURDIR)

site: site-facts ## Build the live docs site to site/dist; needs npm ci in site first
	cd site && npm run build
