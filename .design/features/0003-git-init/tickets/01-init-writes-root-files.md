# 01: `init` writes the root `README.md` and `.gitignore`

**What to build:** After `blueprint init foo` (success path), the project
directory contains a root `README.md` whose entire content is `# foo` plus a
single trailing newline, and a root `.gitignore` of 0 bytes. They sit at the
project root beside `.design/`, not inside it. Nothing about git changes in
this ticket; the two files appear in the tree and are left uncommitted.

This also introduces the project's first test: the CLI entry point invoked
in-process with an argv list, asserting only what a user can observe — the
exit code, what exists on disk, and the exact bytes of the two files.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] `blueprint init foo` exits `0` and creates `foo/README.md`
- [x] `README.md` content is exactly `# foo\n` — one line, one space after `#`, one trailing newline, nothing else
- [x] `blueprint init foo` creates `foo/.gitignore` of size 0
- [x] Both files live at the project root, beside `.design/`, not inside it
- [x] A named first feature (`blueprint init foo bars`) produces `README.md` content exactly `# foo\n` — the feature name does not leak into it
- [x] A project name containing spaces produces `README.md` content `# my project\n` when passed as `my project`
- [x] The tests drive the CLI entry point in-process with an argv list and assert only the exit code and on-disk state
- [x] No test reaches into private helpers or asserts on module structure
