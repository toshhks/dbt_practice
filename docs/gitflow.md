# GitFlow for this repository

## Branches

| Branch | Purpose |
| --- | --- |
| `master` | Stable line. No direct commits. Receives only pull requests from `dev`. |
| `dev` | Integration line. All feature work merges here first. |
| `feat/*`, `fix/*`, `chore/*`, `test/*`, `docs/*`, `refactor/*` | Short-lived branches cut from `dev` and merged back into `dev` by pull request. |

Default branch on GitHub is `master`.

## Why the first commit must land on `master`

If `dev` (or a feature branch) is created and pushed before `master` has a commit:

- Git has no real `master` ref, so a pull request into `master` cannot be opened.
- The first pushed branch becomes the GitHub default branch, which can leave `dev` as default instead of `master`.
- Creating `master` later with an orphan history forces unrelated-histories merges and a broken review flow.

Correct bootstrap order:

1. First commit on `master` (`README.md`, `.gitignore`).
2. Push `master` and set it as the repository default branch.
3. Create `dev` from `master`, make a small documentation change, open `dev` → `master`, merge.
4. Cut feature branches from `dev` only after that.

## Day-to-day flow

```text
master
  ^
  |  release PR (dev → master)
  |
  dev
  ^
  |  feature PR (feat/... → dev)
  |
  feat/my-change
```

1. `git checkout dev && git pull`
2. `git checkout -b feat/short-name`
3. Commit with Conventional Commits in English.
4. Push and open a pull request into `dev`.
5. Review and merge the pull request yourself.
6. After merge into `dev`, open a release pull request `dev` → `master` when the block is ready to publish.

The mentor reviews the finished program later. Mentor is not required as a repository collaborator or as a reviewer on every pull request during development.

## Conventional Commits

Format: `type: short description`

| Type | Meaning |
| --- | --- |
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `chore` | Maintenance |
| `test` | Tests |
| `refactor` | Refactor without behaviour change |

Examples:

```text
chore: initialize repository
docs: describe development workflow
feat: add pagila setup dag
fix: assert airflow uses AIRFLOW_DEV role
```

## Language

All repository text is English: commits, README, docs, comments, SQL comments, dbt descriptions, and pull request titles and bodies.
