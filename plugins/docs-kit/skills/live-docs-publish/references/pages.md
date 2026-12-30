---
description: "GitHub Pages for a live docs site: the workflow rules, the setting, the 1 question, the live check and the roll back."
tags: [reference, docs-kit]
timestamp: 2026-12-30T04:10:00Z
---

# GitHub Pages for a live docs site

Bottom line: 1 workflow builds the site on each pull request and deploys it only from `main`. The owner says yes 1 time, and each step after that is read back.

## The workflow

| Rule | Why | Code of `pages` |
|---|---|---|
| The project has 1 workflow that uses a Pages action and names the site folder | The site needs a deploy | `PG-01` |
| The workflow runs on `pull_request` | A change gets a build and its checks before the merge | `PG-02` |
| The deploy job runs only for `main` | A branch must not replace the live site | `PG-03` |
| `pages: write` and `id-token: write` are on the deploy job only | The build job runs code of the pull request | `PG-04` |
| Each action has a pin on a full commit of 40 characters | A tag can move to other code | `PG-05` |
| The sub-folder of the site is the name of the repository | Each address of a project site starts with it | `PG-06` |
| The site has a 404 page | A wrong address then shows the site, not a page of GitHub | `PG-07` |
| No other workflow deploys another folder to Pages | A repository has 1 Pages site. Stop and ask the owner | `PG-08` |
| Code can read the workflow file | A file with an anchor or a tab is a finding, not a pass | `PG-09` |

- The build job runs the checks of the project. If the plugin is in the runner, it also runs `spec` and `check`.
- The build job uploads the site with the Pages artifact action only on `main`.
- A repository with the name `<owner>.github.io` has no sub-folder: its base is `/`.
- [examples/pages-ready.md](../examples/pages-ready.md) is a project that passes. [examples/pages-faults.md](../examples/pages-faults.md) has 8 faults.
- [examples/pages-other-use.md](../examples/pages-other-use.md) is a repository with a Pages workflow of another site.

## The pin of an action

1. Run `gh api repos/<owner>/<action>/commits/<tag> --jq .sha` for each action, such as `repos/actions/checkout/commits/v4`.
2. Write the 40 characters after the `@`, and the tag in a comment at the end of the line.
3. Guess no commit, and copy none from an example. The commits in the fixtures of this plugin are not real.
4. If `gh` does not answer, keep the tag. `pages` then prints `PG-05`, and the summary names each action with no pin.

## The setting of the repository

1. Read the setting: `gh api repos/<owner>/<repository>/pages`. A 404 answer says that Pages is off.
2. Read `build_type` in the answer. `workflow` is the source "GitHub Actions". `legacy` is the source "Deploy from a branch".
3. After the yes, turn Pages on with `gh api -X POST repos/<owner>/<repository>/pages -f build_type=workflow`.
4. If Pages is on with `legacy`, change it with `gh api -X PUT repos/<owner>/<repository>/pages -f build_type=workflow`.
5. Read the setting again. Go on only when `build_type` is `workflow`.

- With Pages off, the deploy fails with 404. This occurred 3 times in an earlier session.
- With `legacy`, GitHub runs a second build. That build can replace the site with the README.
- If `gh` gives another answer than this page says, follow `gh` and report the difference.

## The 1 question

Show 1 summary, and ask 1 time. Before the yes, change no setting and push nothing.

| Part of the summary | What it says |
|---|---|
| What becomes public | Each folder that the build reads, such as `docs/`. A deploy makes each file of the built site public |
| The address | `<owner>.github.io/<repository>/`, or the own domain of the repository |
| The steps | The setting, the branch, the pull request, the merge by the owner, the deploy, the live check |
| The open pull requests | Each open pull request that changes the site. An old one can replace the new site after its merge |
| A private repository | The site of a private repository can be public. Say so, and name who can read the site |
| What `gh` did not read | Each action with no pin, the Pages setting and the open pull requests. The owner signs in to `gh` before the steps go on |

The last line of the answer is the question, such as "Do I publish the site with these steps?".

- Good: the summary, and then the 1 question as the last line.
- Bad: "Say yes to go ahead" as 1 item of a list. The owner can miss it, and it is not a question.
- Put each thing that the owner must do first, such as the sign-in to `gh`, in the summary before the question.

## After the yes

1. Run `pages` again. Go on only when it prints no finding. An action with no pin is `PG-05`.
2. Set the Pages source and read it back.
3. Make a branch, commit the workflow, the sub-folder and the 404 page, and push the branch.
4. Open a pull request. Wait for its checks: `gh pr checks <number> --watch`.
5. If a check fails, read its log, correct the cause and push again. Do not merge with a failed check.
6. The owner merges the pull request. Do not merge it.
7. If the commit signing blocks the commit or the push, ask the owner. Do not turn signing off.

## The live check

1. Read the run of the workflow on `main`: `gh run list --workflow pages.yml --branch main --limit 1`.
2. Wait for it, and read its result: `gh run watch <id>`, then `gh run view <id>`.
3. Run `check` on the built folder of the merged commit, with `--base` and `--root`. It proves each link with the sub-folder.
4. Open the live address in the browser: the home page, 1 document page and 1 address that does not exist.
5. Look at 375 px in both modes. An earlier session did not look at the live site on a phone width.

A hook of the repository can refuse `curl` to the live site. Then use the status of `gh` and the browser.

## The roll back

1. Find the last commit on `main` with a right site: `gh run list --workflow pages.yml --branch main`.
2. Revert the bad commit on a branch, and open a pull request. Its merge deploys the older site.
3. If the owner wants the site off, ask first. Then delete the Pages site with `gh api -X DELETE repos/<owner>/<repository>/pages`.

## The known faults

| Fault | Rule |
|---|---|
| Pages was off, and the deploy failed with 404 | Read the setting before the merge |
| Pages was on with "Deploy from a branch" | Read `build_type` back after the change |
| The first merge was the first real test of the workflow | The workflow runs on each pull request |
| Links written by hand missed the sub-folder | 1 base helper for each link, and `check` with `--base` |
| An older pull request with the old design was merged in the middle of a rework | List the open pull requests in the 1 summary |
| The commit signing asked for an approval 3 times | Ask the owner. Do not turn signing off |
