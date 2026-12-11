# 02: `init` produces a committed repository on `main`

**What to build:** After `blueprint init foo`, `foo/` is a git repository on
branch `main` with exactly one commit, and that commit contains everything
`init` created: the whole `.design/` tree, `README.md`, and `.gitignore`. The
commit message is `init foo`. `git status` is clean immediately afterwards.
The branch is pinned, not inherited from any machine's git configuration.

**Blocked by:** 01: `init` writes the root `README.md` and `.gitignore`

**Status:** ready-for-agent

- [x] `blueprint init foo` exits `0` and leaves `foo/.git` behind
- [x] `git -C foo branch --show-current` prints `main`
- [x] `git -C foo rev-list --count HEAD` prints `1`
- [x] `git -C foo log -1 --pretty=%s` prints `init foo`
- [x] `git -C foo status --porcelain` prints nothing (the only untracked entry would be the empty `tickets/`, which git ignores, and this must be seen as clean)
- [x] The commit tracks `README.md`, `.gitignore`, `.design/adr/` (when non-empty), and the first feature's `spec.md`
- [x] A named first feature still yields the commit message `init foo`
- [x] The branch name is `main` even on a machine whose `init.defaultBranch` is set to something else
- [x] git is invoked as an argv list, never a shell string
