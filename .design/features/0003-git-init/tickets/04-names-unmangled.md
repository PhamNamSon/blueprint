# 04: Names reach git and the written files unmangled

**What to build:** Whatever the project name contains — spaces, quotes, a
dollar sign — it arrives in `README.md` and in the commit message exactly as
the caller passed it, with no shell interpretation anywhere. A name is never
rejected for its contents; the tool trusts it.

Feature 0002's ticket 04 already pins what the shell does to a spaced name
before the tool sees it. This ticket pins the tool's own consequence: the
name is carried into file content and into git as an argument, never spliced
into a shell string.

**Blocked by:** 02: `init` produces a committed repository on `main`

**Status:** ready-for-agent

- [x] `blueprint init 'my project'` produces `README.md` content `# my project\n`
- [x] The resulting commit message is `init my project`
- [x] A name containing a double quote reaches both `README.md` and the commit message unchanged
- [x] A name containing a `$` reaches both `README.md` and the commit message unchanged, with no variable expansion
- [x] A name containing a backtick reaches both unchanged, with no command substitution
- [x] `git` is invoked with an argument list; no invocation uses a shell
- [x] The `git log` output contains the name verbatim, not a shell-mangled variant
