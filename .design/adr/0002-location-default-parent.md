# 0002 — `blueprint` command, a default parent with `--location`, and no name validation

Status: accepted
Date: 2026-12-10

## Context

ADR 0001 settled the layout but left the invocation open: every command took
an explicit parent positional, and the glossary promised the tool would never
assume a default parent or guess a mount name. Using it, that positional is
clutter — the machine has one place projects live, and naming it on every run
adds noise. The spec also carried a name regex (`^[a-z][a-z0-9-]+$`) whose only
job was guarding path components the tool was about to create; it turned a
typo into a second failure mode to explain.

## Decision

- The command is named `blueprint`, installed as a console script
  (`blueprint = "blueprint.cli:main"`). Installed via `pyproject.toml`; the
  package is standard-library-only.
- `init` takes: `blueprint init <project_name> [feature] [--location <parent>]`.
  The project name is the only required positional. There is no positional
  parent.
- A built-in default parent is hardcoded: `/run/media/namson/workspace/personal`.
  `--location <parent>` replaces it. Nothing else supplies a parent: no
  environment variable, no config file, no mount detection.
- The parent argument may be any path. It is normalized before use: trailing
  slashes stripped (for example `/mnt/workspace` and `/mnt/workspace/` both
  join to `/mnt/workspace/abc`). It is not `realpath`-ed, not `~`-expanded,
  and symlinks are not resolved.
- Parent must already exist when `init` runs. The tool creates the project
  directory only; it never creates the parent chain.
- Names are trusted. `init` performs no name validation: anything argparse
  hands it becomes the project directory name verbatim. A bad name is the
  caller's error and fails only because the filesystem rejects it, if it does.
- `init` refuses if any entry already exists at `<parent>/<name>/`: a regular
  file, a symlink (dangling or not), or a directory all block it. The check is
  `os.path.lexists`.
- The first feature of a project is always numbered `0001`; `init` writes it
  literally. Scanning for numbers exists only in `feature`.
- If a write fails partway through `init`, everything this run created is
  removed and the command exits `1`.

## Consequences

- ADR 0001's "every command takes the parent path" and the glossary's claim
  that the tool never assumes a default parent are reversed. The **Parent**
  term is rewritten to match.
- `feature` will mirror the same shape later (`blueprint feature <project_name>
  [feature] [--location <parent>]`) and share the flag semantics; its own
  design work is out of scope here.
- Because names are unvalidated, `blueprint init /tmp/x proj` will silently
  create a project named `/tmp/x`. Accepted: the help text describes the
  positional as the project's *name*, not a path, and the tool trusts it.
  Names may contain spaces; quoting is the caller's obligation (the shell
  splits before the tool sees anything), so `blueprint init my project`
  creates a project named `my` with `project` as the first feature name.
- The success line echoes the path the caller supplied, not the resolved
  target. If `--location` is a symlink to a directory, the project is created
  through the link and the line prints the link path. Two paths to the same
  directory are the same target: creating the same project name through both
  makes the second run fail at the target-exists check.
- The hardcoded default makes the tool's behaviour depend on a machine path.
  On a machine without that path, `init` fails at the parent-exists check until
  `--location` is passed. Accepted for a personal tool.
- Errors are exactly: missing `<project_name>` (argparse, exit `2`); parent
  missing, target exists, or filesystem failure (exit `1`). There is no exit
  `2` for a bad name.

## Considered options

- **Keep the positional parent** (`init <parent> <name>`) alongside
  `--location`: two ways to say the same thing, and both-at-once needs a
  precedence rule. Dropped.
- **Keep the name regex** and exit `2` on bad input: gives scripts a
  distinguishable error, but the layout rule lives in a hand-written regex
  that the filesystem already enforces well enough for one person's use. The
  spec's own seam ("observable behaviour only") is served by the simpler
  surface.
