# 02: `init` creates the project at the default parent

**What to build:** `blueprint init <project_name>` creates a **Project** at the
built-in default parent, with the full **Design** tree and its first
**Feature** ready to be worked on. The run prints exactly one line,
`create project '<name>' at <path>`, where `<path>` is the full created
directory path, and exits `0`.

**Blocked by:** 01: `blueprint` command exists and parses

**Status:** ready-for-agent

- [x] Project directory is created at `<default-parent>/<project_name>/`
- [x] `.design/adr/` exists inside the project
- [x] `.design/features/` exists inside the project
- [x] First feature directory is `0001-init`
- [x] `0001-init/spec.md` exists and is exactly 0 bytes
- [x] `0001-init/tickets/` exists and is empty
- [x] Nothing else is created at the project root
- [x] stdout is exactly one line: `create project '<name>' at <path>`
- [x] Exit code is `0`
