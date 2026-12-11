# 0003 — `init` commits the new project, and never preflights git

Status: accepted
Date: 2026-12-10

## Context

ADR 0001 stated the tool makes no subprocess call and does no git automation.
ADR 0002's `init` therefore created folders and files only. In use, every new
project begins with the same four commands — `git init`, `git add -A`,
`git commit`, and the creation of a root `README.md` and `.gitignore` — and
the tool exists to remove exactly that kind of repetition.

## Decision

- After building the tree, `init` runs `git init -b main`, `git add -A`, and
  `git commit -m "init <project_name>"`, each as an argv list (never
  `shell=True`), so names containing spaces or quotes cannot be reinterpreted.
- The branch is pinned with `-b main` rather than taken from
  `init.defaultBranch`. The branch name is a decision, not a property of the
  machine.
- `init` also writes a root `README.md` of exactly `# <project_name>\n` and a
  0-byte root `.gitignore`.
- **No preflight.** The tool does not ask git whether an author identity
  exists and does not probe for the git binary. It runs the commands; if any
  fails it removes everything this run created and exits `1`. A missing git or
  an unconfigured identity therefore costs a build and a rollback, not a
  separate check.
- The `.design/features/0001-<feature>/tickets/` directory stays empty and
  untracked. No `.gitkeep` is written: git does not carry empty directories,
  and a clone will not contain `tickets/`. Accepted.
- No GitHub, no network, no `.env`, no config file. Identity is whatever the
  machine's git resolves; the tool is identity-agnostic.

## Considered options

- **Preflight `git config --get user.name` / `user.email` and refuse before
  writing.** A clearer error, a cheaper failure, no throwaway build. Dropped
  because it duplicates the knowledge git already has and adds a check that
  must be kept in step with git's own resolution rules. Running the command
  and letting it fail uses one source of truth.
- **Write a `.env` and read identity from it.** Would make `blueprint` a
  source of author identity, which is false if the CLI is run by someone else,
  and reintroduces a config file ADR 0002 refused. Dropped.
- **Commit only when an identity resolves, otherwise warn and exit `0`.**
  Keeps the tree but breaks the promise that `init` produces a committed
  repository. Dropped.
- **Let `init.defaultBranch` decide the branch.** Cheaper, but the resulting
  branch depends on each machine's config. Dropped.
- **A `.gitkeep` in `tickets/`.** Makes the empty directory survive a clone,
  at the cost of writing a file into a container ADR 0001 defined as empty.
  Dropped.

## Consequences

- The claim in ADR 0001 that the tool "makes no subprocess call" no longer
  holds. That ADR carries a pointer to this one.
- `init` now has a genuine failure mode that costs a full build: on a host
  without a configured git identity it creates the tree, fails at commit, and
  deletes it. This is the deliberate price of having no preflight.
- Because commit failure is detected only at the end, an error message cannot
  distinguish "git not installed" from "identity unset" without reading git's
  own stderr; the tool passes that through rather than classifying it.
- `--location` is documented as `--location=<parent>`. `--location <parent>`
  continues to work; both are argparse spellings of the same argument, and
  nothing in the code distinguishes them.
