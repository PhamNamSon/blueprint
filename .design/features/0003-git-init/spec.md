## Problem Statement

Starting a new project means four manual commands after the folders exist:
`git init`, `git add -A`, `git commit`, plus remembering to write a root
`README.md` and a root `.gitignore`. `blueprint init` already creates the
project directory and its **Design** tree, so the scaffolding stops one step
short of a project that is actually ready to work in — one with a first commit
on `main` and nothing uncommitted.

## Solution

`blueprint init` finishes the job. After it builds the **Project** and its
**Design** tree, it writes a root `README.md` and a 0-byte root `.gitignore`,
then runs `git init -b main`, `git add -A`, and
`git commit -m "init <project_name>"`. If any part fails — git missing, git
refusing to commit — the whole project directory is removed and the command
exits `1` with git's own error.

The tool performs **no preflight**: it does not ask git whether an author
identity exists and does not probe for the git binary. It runs the commands
and lets git fail. On a machine where git is not configured, `init` builds
the tree, fails at the commit, and deletes it.

Nothing else about `init` changes. `DEFAULT_PARENT` stays
`/run/media/namson/workspace/personal`. `--location <parent>` stays
overridable. No `.env`, no config file, no environment variables, no GitHub.

## User Stories

1. As the `blueprint` user, I want `blueprint init foo` to leave behind a
   directory that is already a git repository, so that I do not type
   `git init` again.
2. As the `blueprint` user, I want the first commit to already exist, so that
   my next `git log` shows the birth of the project rather than an empty
   repository.
3. As the `blueprint` user, I want that first commit on `main`, so that I do
   not have to rename a branch whose name depends on git's defaults.
4. As the `blueprint` user, I want the first commit to contain everything
   `init` created — the whole **Design** tree plus the root files — so that
   `git status` is clean on a fresh project.
5. As the `blueprint` user, I want a root `README.md` whose first line is
   `# <project_name>`, so that the project is not anonymous in a file listing
   or on a forge that renders it.
6. As the `blueprint` user, I want a root `.gitignore` that exists and is
   empty, so that I have a file to start adding ignore rules to instead of
   remembering to create one.
7. As the `blueprint` user, I want a named first feature (`blueprint init foo
   bars`) to commit under the same single `init foo` message, so that the
   commit message does not depend on whether I named the feature.
8. As the `blueprint` user, I want a failed commit to leave **nothing**
   behind — no half-built directory with an uncommitted tree — so that I can
   fix the cause and rerun without cleaning up first.
9. As the `blueprint` user, I want git's own error text when the commit
   fails, so that I can see it is an identity problem rather than read a
   paraphrase of it.
10. As the `blueprint` user, I want no identity prompt or configuration step
    inside the tool, so that identity remains a property of this machine's
    git, exactly as it is for every other repository I have.
11. As the `blueprint` user, I want `--location=/some/where` to work the same
    as `--location /some/where`, so that I can spell the flag either way.
12. As the `blueprint` user, I want the success line to keep printing the
    path I supplied, including a symlinked parent, so that the output matches
    what I typed.
13. As the `blueprint` user, I want the project name to reach git unchanged —
    spaces and quotes included — so that the commit message and README are not
    mangled by shell interpretation.
14. As the `blueprint` user, I want an empty `tickets/` not to make git dirty,
    so that I am not told about untracked content I did not create.

## Implementation Decisions

- `init` gains three steps after the existing build: write the root
  `README.md`, write the root `.gitignore`, run the three git commands. The
  build order is project directory → **Design** tree → first **Feature**'s
  `spec.md` → first **Feature**'s `tickets/` → `README.md` → `.gitignore` →
  `git init -b main` → `git add -A` → `git commit`.
- `README.md` is exactly `# <project_name>\n`: one line, one space after the
  `#`, one trailing newline, nothing else. `.gitignore` is created, never
  written to.
- The **Project**'s layout module gains the two root paths (`readme_path`,
  `gitignore_path`) beside the existing `design_root`, `adr_dir`,
  `features_dir`, `feature_dir`, `spec_path`, and `tickets_path`. Layout stays
  the single place that knows the on-disk shape.
- The scaffold module gains one responsibility it did not have: running
  subprocesses. Its module docstring's "no subprocess call, no git, no
  config" claim becomes false and must be updated with the code.
- Every git invocation is an argv list, never a shell string, and the
  environment is passed through unchanged. The project name is never
  interpolated into a shell; it reaches git only as an argument element of the
  commit message.
- The commit message is `init <project_name>`, regardless of whether a first
  **Feature** name was supplied.
- Failure handling is the existing rule, widened to cover the new step types:
  any `OSError` *or* any non-zero subprocess exit rolls back everything this
  run created (one recursive delete of the project directory) and raises the
  state error the CLI already turns into exit `1`. The original cause is kept
  — git's stderr is what the user reads.
- No preflight checks. No identity probe, no `git --version` probe, no
  `shutil.which` guard. This is a deliberate decision with a visible cost; it
  is recorded in ADR 0003.
- `DEFAULT_PARENT` is unchanged and remains the only default parent source.
  `--location` remains the only override.
- `--location=value` is documented as an accepted spelling. `--location
  value` keeps working. Nothing in the parser changes, and the help text is
  left as it is today (`--location <parent>`, showing the default parent).
- The first **Feature** number stays `0001`, written literally. No scanning
  for numbers is added.
- No `.gitkeep` is written into `tickets/`. Git does not track empty
  directories, so a clone will not contain `tickets/`. Accepted, and recorded
  in ADR 0003.

## Testing Decisions

- A good test here drives the command as a user does and asserts only what a
  user can observe: the exit code, what exists on disk afterwards, the bytes
  of the two root files, and git's own view of the repository. No test reaches
  into private helpers, counts calls, or asserts on module structure.
- One seam: the CLI entry point, invoked in-process with an argv list. It is
  the highest seam available, it is the function the console script calls, and
  every behaviour above is observable through it. No new seam is introduced.
- Tests that inspect the created repository shell out to `git` themselves
  (`rev-parse`, `branch --show-current`, `rev-list --count HEAD`). They read a
  repository the tool built; they do not test git.
- The commit-failure test must control git's identity rather than inherit the
  machine's. It provides a temporary home directory and neutralises
  `GIT_CONFIG_GLOBAL` / `GIT_AUTHOR_*` / `GIT_COMMITTER_*` in the environment
  handed to the tool, so the failure is deterministic on any machine. Without
  that control the test passes or fails depending on who runs it.
- Prior art: there is none. The repository contains no tests today — no test
  directory, no test configuration in the packaging metadata. The first test
  file in this project is also the first proof that the CLI seam is worth
  having, and the remaining tickets for this feature hang off it.
- Exit `2` cases (argparse rejecting a bad call) are already covered by the
  prior feature's tickets and are not retested here. This feature tests exit
  `0` and exit `1` only.

## Out of Scope

- Any GitHub work: creating a remote, pushing, authentication, `gh`, tokens,
  network access of any kind.
- `.env`, `config.yaml`, any config file, any environment variable as a
  configuration source. The idea of reading identity from a `.env` was
  explored and dropped.
- The `--personal` flag and a `mode:` setting. Parked, not designed here.
- Changing `DEFAULT_PARENT`, or adding another default parent.
- Changes to `blueprint feature` (not yet built). It may later mirror this
  behaviour; that is its own design work.
- Validating project or feature names.
- Making `tickets/` survive a clone (no `.gitkeep`).
- Test infrastructure beyond the one seam: no coverage tooling, no CI, no
  shared fixtures library.

## Further Notes

- The decision to have no preflight was made against a concrete observation on
  the host where this was designed: `git commit` fails there with exit `128`
  (`Author identity unknown … unable to auto-detect email address`) while
  `git init -b main` succeeds. So the failure path is real, not theoretical,
  and it is the common case on a fresh machine until identity is configured.
- ADR 0001's claim that the tool makes no subprocess call is now false; that
  ADR carries a pointer to ADR 0003. ADR 0002 is untouched — nothing it
  decided about the command surface changes.
- The glossary gains no terms and loses none. `Project`, `Design`, `Feature`,
  `Spec`, `Tickets`, and `Parent` keep their meanings; the added root files
  are files, not vocabulary.
