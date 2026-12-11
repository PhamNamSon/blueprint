# 01: `blueprint` command exists and parses

**What to build:** After installation, a command named `blueprint` is
available anywhere on `PATH`. Running it with no arguments prints usage and
exits `2`. Running an unknown subcommand exits `2`. Running `blueprint init`
with no project name exits `2`. This ticket writes nothing to disk; it makes
the command exist and makes its argument surface reject malformed calls.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A `blueprint` console script is on `PATH` after installing the package
- [ ] `blueprint` with no arguments exits `2` and prints usage
- [ ] `blueprint <unknown-subcommand>` exits `2`
- [ ] `blueprint init` with no project name exits `2`
- [ ] No filesystem changes occur on any of the above
