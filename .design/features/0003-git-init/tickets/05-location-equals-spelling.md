# 05: `--location=<parent>` works with the `=` spelling

**What to build:** `blueprint init foo --location=/tmp/x` creates
`/tmp/x/foo/` with the full tree, root files, and commit. The `=` spelling is
the documented one and is the form this ticket pins. When the parent path is a
symlink to a directory, the project is created inside the link's target and
the success line still prints the link path as supplied, not the resolved
target. When two different paths reach the same directory, creating the same
project name through both fails the second run at the target-exists check.

No parser change is expected: cmd-line `--opt=value` is already the standard
spelling. This ticket exists to prove the documented form does what 0002
promised for the space form, with the finished tree in place.

**Blocked by:** 02: `init` produces a committed repository on `main`

**Status:** ready-for-agent

- [x] `blueprint init foo --location=/tmp/x` exits `0` and creates `/tmp/x/foo/`
- [x] The resulting project contains the full `.design/` tree, `README.md`, `.gitignore`, and one commit on `main`
- [x] `--location=/tmp/x/` (trailing slash) produces the same `/tmp/x/foo/`
- [x] A symlinked parent creates the project inside the link's target
- [x] With a symlinked parent, the success line prints the link path as supplied, not the resolved target
- [x] Creating the same project name through two paths that reach the same directory fails the second run at the target-exists check
- [x] The success line still echoes the path the caller supplied
