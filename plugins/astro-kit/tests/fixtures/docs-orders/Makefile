STORE ?= north

.PHONY: help setup start test eval orders

help: ## List the targets
	@grep -E '^[a-z]+:' Makefile

setup: ## Install the tools
	uv sync

start: setup ## Start the service on port 8000
	uv run store-orders serve

test: ## Run the tests
	uv run pytest -q

eval: ## Check the totals and write eval/results.json
	uv run python eval/run.py

orders: ## Print the open orders of the store
	uv run store-orders list --store $(STORE)
