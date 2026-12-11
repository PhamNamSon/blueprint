# 03: `init` rolls back everything when git fails

**What to build:** When git cannot finish the job — no author identity
configured, or git missing from `PATH` — `blueprint init foo` exits `1`,
prints git's own error text, and leaves **no** `foo/` directory behind. The
tree is built first and then removed, because the tool performs no preflight
checks; that is the accepted cost of the design. The user can fix the cause
and rerun without cleaning up.

The test must not depend on whose machine runs it: it provides a temporary
home directory and neutralises `GIT_CONFIG_GLOBAL`, `GIT_AUTHOR_NAME`,
`GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, and `GIT_COMMITTER_EMAIL` in the
environment it hands to the tool, so the missing identity is deterministic.

**Blocked by:** 02: `init` produces a committed repository on `main`

**Status:** ready-for-agent

- [x] With no author identity available, `blueprint init foo` exits `1` and no `foo/` directory exists afterwards
- [x] The error message passed through to the user contains git's own text, not a paraphrase
- [x] With git absent from `PATH`, `blueprint init foo` exits `1` and no `foo/` directory exists afterwards
- [x] Rollback removes everything this run created, including a partially populated `.design/` tree
- [x] The rollback never masks the original error with its own failure
- [x] The parent directory is left exactly as it was found
- [x] The identity-failure test controls the environment (temporary home, neutralised config and author variables) rather than inheriting the machine's git identity
- [x] The test passes deterministically on a machine with a configured identity and on one without
