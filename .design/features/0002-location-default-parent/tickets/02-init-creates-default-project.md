# 02: `init` creates the project at the default parent

**What to build:** `blueprint init <project_name>` creates a **Project** at the
built-in default parent, with the full **Design** tree and its first
**Feature** ready to be worked on. The run prints exactly one line,
`create project '<name>' at <path>`, where `<path>` is the full created
directory path, and exits `0`.

**Blocked by:** 01: `blueprint` command exists and parses

**Status:** ready-for-agent

- [ ] Project directory is created at `<default-parent>/<project_name>/`
- [ ] `.design/adr/` exists inside the project
- [ ] `.design/features/` exists inside the project
- [ ] First feature directory is `0001-init`
- [ ] `0001-init/spec.md` exists and is exactly 0 bytes
- [ ] `0001-init/tickets/` exists and is empty
- [ ] Nothing else is created at the project root
- [ ] stdout is exactly one line: `create project '<name>' at <path>`
- [ ] Exit code is `0`
