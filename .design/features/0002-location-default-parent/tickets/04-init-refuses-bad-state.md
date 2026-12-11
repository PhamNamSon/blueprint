# 04: `init` refuses and reports bad state

**What to build:** `blueprint init` fails cleanly whenever the target cannot
safely be created. If the parent does not exist, it exits `1` and writes
nothing — it never creates the parent chain. If any entry already exists at
`<parent>/<name>/` — a directory, a regular file, or a symlink, including a
dangling one — it exits `1` and writes nothing. Names are taken verbatim: a
name containing spaces is not rejected. Spaces need quoting at the shell, so
`blueprint init 'my project'` creates a project named `my project`, while the
unquoted `blueprint init my project` creates a project named `my` with
`project` as the first feature name. Neither form is an error.

**Blocked by:** 02: `init` creates the project at the default parent

**Status:** ready-for-agent

- [x] A missing parent (default or `--location`) exits `1` and creates nothing
- [x] The parent chain is never created by `init`
- [x] A pre-existing directory at the target path exits `1` and leaves it untouched
- [x] A pre-existing regular file at the target path exits `1` and leaves it untouched
- [x] A pre-existing symlink at the target path — dangling or not — exits `1` and is not followed
- [x] The existence check treats any filesystem entry as "exists", never only directories
- [x] `blueprint init 'my project'` creates a project named `my project`
- [x] Unquoted `blueprint init my project` creates a project named `my` with first feature `project`
- [x] Neither spacing form exits `2`; a name with a space is never rejected by the tool
- [x] Nothing is written to disk on any of the above failures
