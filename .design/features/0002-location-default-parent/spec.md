## Problem Statement

The `blueprint` command does not exist yet. The design work for it has settled,
but the tool itself — the thing that can be run and will create the project
structure — has not been built.

The `init` command is the first of two, and the one that has to be built first:
without it there is no project for `feature` to extend. The user invokes it
from anywhere on the machine and expects a complete, empty project to appear at
a predictable place, with no hand-created folders and no remembered layout.

A second problem: the invocation contract that the first spec assumed has been
reversed. The tool no longer takes a parent path as a positional argument; it
has one built-in place projects live and a `--location` flag to override it for
a one-off run. And project names are no longer validated against a regex — the
tool trusts whatever it is given. These are recorded in ADR 0002 and must be
reflected here, not invented afresh.

## Solution

A command-line scaffolder installed as a console script named `blueprint`,
runnable from anywhere on `PATH`. This feature delivers **two** things — the
command and the `init` subcommand:

- `main` — the console-script entry point, the argument parser, and the
  dispatch to the subcommands. This is the part that makes `blueprint` exist as
  a command on the machine.
- `init` — creates a new project at the default parent, or at the parent named
  by `--location`.

```text
blueprint init <project_name> [feature] [--location <parent>]
```

The project name is the only required positional. `feature` names the first
feature; absent it, the first feature is `init`. `--location` replaces the
built-in default parent for this run only.

A **Project** is a single flat directory, `<parent>/<project_name>/`, holding
the code and one hidden design folder, `.design/`. `.design/` holds `adr/` and
`features/`. Each feature directory arrives ready to be worked on: a 0-byte
`spec.md` and an empty `tickets/` directory. The scaffolder creates the empty
containers and stops; it never writes content into them.

The first feature of a project is always `0001`. With no `feature` argument it
is `0001-init`; with one it is `0001-<feature>`. `init` writes `0001`
literally — it does not scan, because on a fresh project there is nothing to
scan.

The tool creates folders and files and nothing else. It makes no subprocess
call, initialises no repository, and reads no configuration file.

## User Stories

1. As a project owner, I want to install a command named `blueprint` that runs
   from anywhere on `PATH`, so that I never invoke a path or a Python script
   directly.
2. As a project owner, I want `blueprint init <name>` with no other arguments
   to create a project at the default parent, so that the common case is one
   word of typing.
3. As a project owner, I want the default parent to be a fixed place on the
   machine (`/run/media/namson/workspace/personal`), so that I always know
   where a project went without reading output.
4. As a project owner, I want `--location <parent>` to replace the default
   parent for one run, so that I can create a project somewhere else without
   editing code.
5. As a project owner, I want `--location` to accept any parent path, with or
   without a trailing slash — for example `/mnt/workspace` and
   `/mnt/workspace/` both produce `/mnt/workspace/abc` for a project named
   `abc` — so that where I point the tool is where the project lands.
6. As a project owner, I want the success line to echo the path I supplied
   rather than a resolved target, so that when `--location` is a symlink the
   output names the path I typed.
6. As a project owner, I want the parent to be required to exist, so that a
   typo in `--location` fails loudly instead of creating a tree of folders I
   never named.
7. As a project owner, I want `init` to create only the project directory and
   never its parent chain, so that the tool creates exactly where I said and
   nowhere else.
8. As a project owner, I want the created project to contain a `.design/`
   folder and code at the root, so that the design record lives beside the
   code in one directory.
9. As a project owner, I want the created project to contain `.design/adr/`, so
   that project-wide decisions have a known location before the first decision
   is written.
10. As a project owner, I want the created project to contain
    `.design/features/`, so that every project is feature-ready immediately.
11. As a project owner, I want `init` to create a first feature named
    `0001-init` by default, so that a project always has at least one place to
    write down what it is for.
12. As a project owner, I want to pass a name to `init`
    (`init <project> <feature>`), so that the first feature carries a
    meaningful name instead of `init`.
13. As a project owner, I want that first feature to always be numbered
    `0001`, so that its number never depends on whether a name was given.
14. As a project owner, I want the first feature directory to be named
    `<xxxx>-<name>`, so that features are ordered by creation.
15. As a project owner, I want that first feature directory to contain a 0-byte
    `spec.md`, so that there is an obvious empty file to start writing in.
16. As a project owner, I want that first feature directory to contain an empty
    `tickets/` directory, so that work items have a defined home beside the
    spec from the first day.
17. As a project owner, I want `tickets/` created on every project, so that the
    layout never depends on whether tickets exist yet.
18. As a project owner, I want `spec.md` to be exactly 0 bytes, so that an
    empty spec is unmistakable and I know the tool did not write placeholder
    text.
19. As a project owner, I want `.design/` hidden from plain `ls`, so that the
    project root shows code first.
20. As a project owner, I want `init` to refuse when any entry already exists
    at the target path — a directory, a regular file, or a symlink — so that
    running it twice never destroys work and never follows a link.
21. As a project owner, I want `init` to refuse when the parent does not exist,
    so that I notice a typo immediately rather than creating an orphan
    directory.
22. As a project owner, I want the tool to trust the project name verbatim,
    with no validation, so that I am never second-guessed by the tool and a bad
    name fails only if the filesystem rejects it.
23. As a project owner, I want exactly one success line per run of the form
    `create project '<name>' at <path>`, where `<path>` is the full path of
    the created directory, so that output is scriptable.
24. As a script author, I want a missing `<project_name>` to exit `2`, so that
    I can distinguish a malformed call from an environment problem.
25. As a script author, I want state errors (parent missing, target exists,
    filesystem failure) to exit `1`, so that automation can react
    appropriately.
26. As a script author, I want nothing left on disk when a command fails, so
    that a non-zero exit means the disk is unchanged — including when a write
    fails partway through.
27. As a script author, I want `init` to clean up anything it created when a
    write fails midway, so that a half-built project never looks like a real
    one.
28. As a maintainer, I want the command installed as a console script
    (`blueprint = "blueprint.cli:main"`) via `pyproject.toml`, so that
    installation is standard and the entry point is recorded in packaging, not
    in prose.
29. As a maintainer, I want the parser structured so that adding a subcommand
    does not touch the existing one, so that `feature` lands later as an
    addition and not a rewrite.
30. As a maintainer, I want the layout knowledge concentrated in one place, so
    that a change to the project structure is a one-location change.
31. As a maintainer, I want the tool to depend on nothing beyond the Python
    standard library, so that it runs anywhere Python 3 runs.
32. As a maintainer, I want `init` to write `0001` literally rather than scan
    for a next number, so that the scan logic cannot leak into a command that
    never needs it.
33. As a documentation owner, I want this project's own features documented
    through the same process as any other project, so that the tool dogfoods
    its own convention — with `spec.md` created as a 0-byte empty file, never
    written by the tool.

## Implementation Decisions

- **Command and entry point.** The command is named `blueprint` and installed
  as a console script (`blueprint = "blueprint.cli:main"`) via
  `pyproject.toml`. The installable package is standard-library-only. `main.py`
  at the project root is an optional developer shim that calls `main()` and
  exits with its return code; it is not the delivered entry point and is not a
  tested surface.
- **Invocation shape.** `blueprint init <project_name> [feature]
  [--location <parent>]`. One required positional (the project name), one
  optional positional (the first feature's name), one optional flag (the
  parent). There is no positional parent; ADR 0001's "every command takes the
  parent path" is reversed by ADR 0002.
- **Default parent.** A hardcoded constant, `/run/media/namson/workspace/personal`.
  No environment variable, no config file, no working-directory fallback, no
  mount detection. It is a constant in code; changing it is a code edit.
- **`--location` semantics.** Replaces the default parent for that run. The
  flag and any notion of a positional parent never coexist, so no precedence
  rule exists.
- **Parent normalization.** The parent string is stripped of trailing slashes
  before joining; it is not `realpath`-ed, not `~`-expanded, and symlinks are
  not resolved. The project path is then `os.path.join(parent, name)`. The
  parent may be any path; nothing in the tool special-cases the default.
- **Success path is the supplied path.** The output line prints the joined path
  built from the caller's parent string as typed (minus trailing slashes), not
  the resolved location. A symlinked `--location` creates the project through
  the link and reports the link path.
- **Parent must exist.** `init` checks the parent is a directory before writing
  anything. It never creates the parent chain.
- **Existence check.** `init` refuses if `os.path.lexists(project_path)` is
  true: a directory, a regular file, a dangling symlink, or a symlink to a
  directory all block it. The tool never follows or repairs an existing entry.
- **No name validation.** The project and feature names are used verbatim. There
  is no regex, no case-folding, no sanitising. The help text describes the
  first positional as the project's *name*, not a path. Names may contain
  spaces; the shell splits arguments before the tool sees them, so a name with
  a space must be quoted by the caller (`blueprint init 'my project'`). The
  unquoted form is not an error — it simply means a different project.
- **Created layout.** `<parent>/<name>/.design/adr/`,
  `<parent>/<name>/.design/features/0001-<feature|init>/spec.md` (0 bytes), and
  `<parent>/<name>/.design/features/0001-<feature|init>/tickets/`. Nothing
  else is created.
- **First feature numbering.** `0001`, written literally. No scan of
  `.design/features/` occurs in `init`. Scanning exists only in `feature`.
- **Duplicate detection.** Not applicable to `init` on a fresh project; the
  only guard is the existence check on the target directory itself.
- **Output.** Exactly one line on success, matching
  `create project '<name>' at <path>`, where `<path>` is the full created
  directory path as joined from the normalized parent. Nothing else on success.
- **Exit codes.** `2` only for argparse-level failure (notably a missing
  `<project_name>`); `1` for state errors (parent missing, target exists,
  filesystem failure); `0` on success. There is no exit `2` for a bad name,
  because there is no name validation.
- **Failure cleanup.** If any write fails after the project directory is
  created, everything this run created is removed, then the command exits `1`.
  If cleanup itself fails, the command still exits `1` and reports the original
  error rather than masking it.
- **No git automation.** No repository initialisation, no commits, no
  subprocess call.
- **Downstream shape, recorded not built.** `feature` will later mirror this
  command's shape (`blueprint feature <project_name> [feature] [--location
  <parent>]`) and share the flag semantics. Its own design — duplicate-name
  refusal across numbers, scan-based numbering, repairing a missing
  `features/` directory — belongs to that feature's spec, not this one.

## Testing Decisions

- **What a good test is here.** A good test asserts only externally observable
  behaviour: which paths exist after a run, the exact stdout line, the exit
  code, and that nothing was created on failure. A test must not assert
  internal function names, the order of filesystem calls, or the literal text
  of any generated file.
- **One seam: the command line.** Every decision above is observable by
  invoking `blueprint init` with arguments against a temporary parent
  directory and inspecting the result. No module-level seams are introduced. If
  a test needs to reach inside the tool, the behaviour is being asserted at the
  wrong level.
- **The `--location` flag is the test affordance.** Every test points the tool
  at a fresh temporary directory with `--location`. No test depends on
  `/run/media/namson/workspace/personal` existing, so the suite runs on any
  machine.
- **`main.py` is not a second seam.** If it exists, it delegates to the same
  `main()`; testing it separately would duplicate the CLI seam. It is untested
  by design.
- **Coverage of decisions.** Both success paths (default feature, named
  feature); `--location` with and without a trailing slash; the one-line
  success output; refusal when the target is a directory, a file, or a
  symlink; failure when the parent is missing; exit `2` on a missing name;
  exit `0` and a complete tree on success; and nothing left on disk after any
  failure.
- **Manual smoke checklist for `init`.** Missing name (exit 2); parent missing
  (exit 1); target exists (exit 1); a successful run prints one
  `create project '<name>' at <path>` line and exits 0. Nothing else is
  created on failure.
- **No automated test suite is written for the first delivery.** The working
  agreement is manual smoke-testing of each command against a scratch
  directory, then removing the artifacts. The seam above is recorded so that
  adding tests later is a sequencing decision, not a design decision.

## Out of Scope

- The `feature` subcommand. Its invocation shape is recorded for continuity
  only; it is designed and built in its own feature.
- Any command other than `init`.
- Any use of git: `git init`, commits, pushes, subcommands.
- Any policy file, or reading configuration to make decisions.
- Writing the contents of `spec.md`, `GLOSSARY.md`, `tickets/`, or any ADR.
- Creating `GLOSSARY.md` during `init`; it appears only when there is something
  to write.
- Creating a missing parent or any part of the parent chain.
- Name validation, sanitising, or case-folding of project and feature names.
- Re-initialising, repairing, or migrating an existing project.
- A `list` command or any querying of projects and features.
- A dry-run mode.
- Any command that cuts tickets from a spec, or writes a spec.
- Publishing specs to an issue tracker.
- Template files loaded from disk.
- An automated test suite (a sequencing decision, not a design exclusion).

## Further Notes

- `.design/` is hidden from plain `ls` but its contents are hand-edited. This
  is deliberate: the folder is kept out of the way of code at the project root.
- `0001-init` is a placeholder, not a policy: a project with a single unnamed
  feature is expected, and `spec.md` inside it is where the project's purpose
  gets written down.
- Because names are unvalidated, `blueprint init /tmp/x proj` creates a project
  literally named `/tmp/x`. This is accepted, not an oversight: the tool trusts
  the caller, and the help text names the positional as a name rather than a
  path.
- The hardcoded default parent makes the tool's behaviour depend on a machine
  path. On a machine without `/run/media/namson/workspace/personal`, `init`
  fails at the parent-exists check until `--location` is passed. Accepted for a
  personal tool.
- The first feature is `0001` in four digits, matching the ADR file naming
  beside it. The ADR and feature counters are independent namespaces; a shared
  `0001` and slug is coincidence, not a relationship.
- The theme of this feature is the container and the door: `main` makes the
  command exist, `init` makes the project exist, and both stop at creation.
