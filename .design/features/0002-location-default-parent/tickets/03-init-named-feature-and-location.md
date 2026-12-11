# 03: `init` accepts a named first feature and `--location`

**What to build:** `blueprint init <project_name> <feature>` names the first
**Feature** `0001-<feature>` instead of `0001-init`. `--location <parent>`
replaces the default parent for that run, so the project is created at
`<parent>/<project_name>/`. The parent may be any path. It is normalized: a
trailing slash makes no difference, so `/mnt/workspace` and `/mnt/workspace/`
both produce `/mnt/workspace/abc` for a project named `abc`. The success line
echoes the path the caller supplied — including when that path is a symlink —
rather than any resolved target.

**Blocked by:** 02: `init` creates the project at the default parent

**Status:** ready-for-agent

- [ ] `blueprint init <name> <feature>` creates the first feature directory as `0001-<feature>`
- [ ] The first feature is numbered `0001` whether or not a name was given
- [ ] `--location` accepts any parent path, not only the default's filesystem
- [ ] `--location /mnt/workspace` and `--location /mnt/workspace/` both create `/mnt/workspace/<name>/`
- [ ] `--location` does not resolve symlinks, expand `~`, or call `realpath`
- [ ] When `--location` is a symlink to a directory, the project is created inside the link's target
- [ ] When `--location` is a symlink, the success line prints the link path as supplied, not the resolved target
- [ ] Creating the same project name through two paths that reach the same directory fails the second run at the target-exists check
- [ ] A named first feature still contains a 0-byte `spec.md` and an empty `tickets/`
- [ ] Exit code is `0` on every success path
