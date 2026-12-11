## Problem Statement

Setting up a new project and adding a feature to an existing one is manual work
repeated often enough that file and folder creation is error-prone: folders
and placeholder spec files are remembered incorrectly, forgotten, or created in
the wrong place. There is no single place that knows the layout of a project
and can produce it consistently.

A second problem: the agent doing the work has to be re-taught the layout every
time. A written template answers "where does this go" only if someone reads it
first and remembers it. A runnable command answers it once, for every caller.

## Solution

A command-line scaffolder that creates projects and features in the documented
layout on disk. The tool is invoked from anywhere on `PATH`, and every command
takes the **parent** path it should create in:

- `blueprint init <parent> <project_name> [feature_name]` creates a new project.
- `blueprint feature <parent> <project_name> <feature_name>` adds a feature to an
  existing project.

A **Project** is a single flat directory, `<parent>/<project_name>/`, holding
the code and one hidden design folder, `.design/`. `.design/` holds `adr/`,
`features/`, and — once written — `GLOSSARY.md`. Code sits at the project root
beside `.design/`.

Each feature directory arrives ready to be worked on: an empty `spec.md` that
receives the written spec, and an empty `tickets/` directory reserved as the
destination for work items later cut from that spec. The scaffolder only
creates the empty containers; writing into them is a separate step, and no such
step exists in this scope.

The first feature of a project is always `0001`, in four digits. When `init` is
given no feature name, the first feature is `0001-init`; when a feature name is
supplied, the first feature is `0001-<that name>`.

The tool creates folders and files and nothing else. It makes no subprocess
call.

## User Stories

1. As a project owner, I want to run `blueprint init <parent> <name>` and get a
   complete empty project, so that I never have to hand-create the folder
   skeleton.
2. As a project owner, I want the created project to contain a `.design/`
   folder and code at the root, so that the design record lives beside the code
   in one directory.
3. As a project owner, I want the created project to contain `.design/adr/`,
   so that project-wide decisions have a known location before the first
   decision is written.
4. As a project owner, I want the created project to contain
   `.design/features/`, so that every project is feature-ready immediately.
5. As a project owner, I want `init` to create a first feature named
   `0001-init` by default, so that a project always has at least one place to
   write down what it is for.
6. As a project owner, I want to pass a name to `init`
   (`init <parent> <project> <feature>`), so that the first feature carries a
   meaningful name instead of `init`.
7. As a project owner, I want that first feature to always be numbered `0001`,
   so that numbering never depends on whether a name was given.
8. As a project owner, I want each feature directory to be named
   `<xxxx>-<name>`, so that features are ordered by creation.
9. As a project owner, I want each feature directory to contain an empty
   `spec.md`, so that there is an obvious file to start writing in.
10. As a project owner, I want each feature directory to contain a `tickets/`
    directory, so that work items have a defined home beside the spec.
11. As a project owner, I want `tickets/` created empty, so that a feature with
    no tickets yet is not misread as having tickets.
12. As a project owner, I want `features/` to sit alongside `adr/` under
    `.design/`, so that design documents are separated from code by one folder
    only.
13. As a documentation workflow owner, I want to write a spec into an existing
    feature directory, so that producing a spec never has to invent a number or
    a name that the scaffolder owns.
14. As a project owner, I want the `.design/` folder hidden from plain `ls`, so
    that the project root shows code first.
15. As a project owner, I want `init` to refuse to touch an existing project,
    so that running it twice never destroys work.
16. As a project owner, I want to pass the parent path explicitly, so that the
    tool creates exactly where I say and never guesses a mount name.
17. As a project owner, I want `feature <parent> <project> <name>` to work
    against an existing project, so that I can extend a project long after it
    was created.
18. As a project owner, I want a newly added feature to receive the next number
    in sequence, so that the numbering stays dense and ordered.
19. As a project owner, I want two features with the same name to be refused
    under any number, so that a feature name identifies exactly one document
    set.
20. As a project owner, I want a project to count as existing when its
    directory exists, so that no config file decides whether my project is
    real.
21. As a project owner, I want `feature` to fail with a clear message when the
    project does not exist, so that I notice a typo immediately rather than
    creating an orphan project by accident.
22. As a project owner, I want `feature` to create `.design/features/` inside
    a project whose `.design/` exists but whose `features/` is missing, so that
    a project is usable the moment it exists, not repaired after the fact.
23. As a project owner, I want `feature` to start at `0001` when it has to
    create `features/`, so that a project created outside `init` behaves like
    one created by it.
24. As a project owner, I want project and feature names restricted to
    lowercase letters, digits, and hyphens starting with a letter, so that
    names are always safe to use as path components.
25. As a project owner, I want an invalid name rejected before anything is
    written, so that a failed run never leaves partial state.
26. As a project owner, I want exactly one success line per run of the form
    `create project '<name>' at <path>` or
    `create feature '<name>' at <path>`, so that output is scriptable.
27. As a script author, I want bad input (bad names, missing arguments,
    unknown subcommand) to exit `2`, so that I can distinguish my mistake from
    an environment problem.
28. As a script author, I want state errors (target exists, project not found,
    filesystem failure) to exit `1`, so that automation can react
    appropriately.
29. As a script author, I want nothing written when a command fails, so that a
    non-zero exit means the disk is unchanged.
30. As a maintainer, I want the tool split as a thin CLI entry point plus
    supporting modules, so that features added later do not all pile into one
    file.
31. As a maintainer, I want the tool to depend on nothing beyond the Python
    standard library, so that it runs anywhere Python runs.
32. As a maintainer, I want the layout knowledge concentrated in one place, so
    that a change to the project structure is a one-location change.
33. As a documentation owner, I want this project's own features documented
    through the same process as any other project, so that the tool dogfoods
    its own convention — with `spec.md` created as a 0-byte empty file, never
    written by the tool.

## Implementation Decisions

- **Command and entry point.** The command is named `blueprint` and installed
  as a console script (`blueprint = "blueprint.cli:main"`) via
  `pyproject.toml`. The installable package lives at `<project>/blueprint/`.
  `main.py` at the project root is a thin launcher that calls
  `blueprint.cli.main`. Logic lives in supporting modules inside the package,
  so the tool can grow by feature.
- **Invocation and PATH.** The tool is run from anywhere on `PATH`, not from
  inside a project folder. It takes the parent path on every command; it never
  reads a default projects root from the environment and never detects a mount
  name.
- **Commands.** Two subcommands: `init` and `feature`. The parser is
  structured so adding a subcommand does not touch existing ones.
- **`init` signature.** `blueprint init <parent> <project_name> [feature_name]`.
  The optional third positional supplies the name of the first feature; absent
  it, the first feature is `init`.
- **`feature` signature.** `blueprint feature <parent> <project_name>
  <feature_name>`. The feature name is required.
- **Path is the parent, names are appended.** Every command takes the parent
  directory; the project directory is `<parent>/<project_name>/`. The tool
  creates in exactly that location and nowhere else.
- **Created layout.** `init` creates `<parent>/<project_name>/` containing
  `.design/adr/` and `.design/features/`, with the first feature directory
  inside `features/`. Code sits at the project root; nothing else is created.
- **`.design/` is the only documentation root.** The design tree is hidden and
  named `.design/`. It holds `adr/`, `features/`, and `GLOSSARY.md` when
  written.
- **Feature numbering.** Four digits, sequential from `0001`. Anonymous first
  feature: `0001-init`. Named first feature: `0001-<feature_name>`. Later
  features: next number in sequence after the highest existing `xxxx-` prefix.
- **Numbering is scan-based.** The next number is derived by listing
  `.design/features/` and reading existing `xxxx-` prefixes; entries that do
  not match the pattern are ignored. No counter is stored anywhere.
- **ADR and feature numbers are independent namespaces.** Both are four-digit
  and both start at `0001`. `.design/adr/0001-init.md` and
  `.design/features/0001-init/` may share a number and a slug without being
  related; neither counter reads the other.
- **Duplicate detection.** A new feature is refused if any existing
  `xxxx-<name>` directory matches the requested name, regardless of its number.
- **Name validation.** Project and feature names must match
  `^[a-z][a-z0-9-]+$`. Validation runs before any filesystem work.
- **Existence is the project directory.** A project exists when
  `<parent>/<project_name>/` exists. No config file decides existence.
- **`init` never overwrites.** An existing project directory causes a state
  error before anything is written.
- **`feature` aborts before touching `.design/`.** If the project directory
  does not exist, `feature` exits with a state error and creates nothing. It
  never creates a project implicitly.
- **`feature` may create `.design/features/`.** If the project exists but its
  `.design/features/` directory is missing, `feature` creates it and starts
  numbering at `0001`.
- **Feature directory contents.** Every feature directory contains exactly two
  entries: an empty `spec.md` and an empty `tickets/` directory. Nothing is
  written inside `tickets/`; it is reserved so later tooling has a defined
  destination. No tool consumes it in this scope.
- **Feature directory naming.** The directory is `<xxxx>-<name>`, no extension.
  It is a directory because it holds more than one artefact.
- **`spec.md` is created empty.** The tool never writes spec content. The
  scaffolder guarantees the container and stops.
- **The scaffolder does not participate in spec or ticket creation.** It owns
  numbering and naming of the feature directory, then stops. A future spec or
  ticket tool writes into an existing feature directory; it never allocates
  numbers or names.
- **Output.** Exactly one line on success, matching
  `create project '<name>' at <path>` or `create feature '<name>' at <path>`,
  where `<path>` is the created directory. Nothing else on success.
- **Exit codes.** `2` for invalid input (argparse errors, name validation
  failures), `1` for state errors (target exists, project not found,
  filesystem errors), `0` on success.
- **No git automation.** The tool initialises no repository, makes no commit,
  and pushes nothing. It makes no subprocess call.
- **No third-party dependencies.** Standard library only.

## Testing Decisions

- **What a good test is here.** A good test asserts only externally observable
  behaviour: which paths exist after a run, the exact stdout line, the exit
  code, and that nothing was created on failure. A test must not assert
  internal function names, the order of filesystem calls, or the literal text
  of any generated file.
- **One seam: the command line.** Every decision above is observable by
  invoking the tool with arguments against a temporary parent directory and
  inspecting the result. No module-level seams are introduced. If a test needs
  to reach inside the tool, the behaviour is being asserted at the wrong level.
- **The explicit parent path is both a product feature and the test
  affordance.** Each test points the tool at a fresh temporary directory.
- **Coverage of decisions.** Both success paths; duplicate and existing-target
  refusals; missing-project failure; invalid-name failure for both commands;
  default versus named first feature; sequential numbering after pre-existing
  features; and `feature` creating `features/` at `0001` when it is missing.
- **No tests are written for the first delivery.** The working agreement is
  manual smoke-testing of each command against a scratch directory, then
  removing the artifacts. The seam above is recorded so that adding tests
  later is a sequencing decision, not a design decision.
- **Manual smoke checklist for `init`**: missing name (exit 2); parent missing
  (exit 1); target exists (exit 1); a successful run prints one `create
  project '<name>' at <path>` line and exits 0. Nothing else is created on
  failure.

## Out of Scope

- Any command other than `init` and `feature`.
- Any use of git: `git init`, commits, pushes, subcommands.
- Any policy file, or reading configuration to make decisions.
- Writing the contents of `spec.md`, `GLOSSARY.md`, `tickets/`, or any ADR.
- Creating `GLOSSARY.md` during `init`; it appears only when there is
  something to write.
- Re-initialising, repairing, or migrating an existing project beyond creating
  a missing `.design/features/`.
- A `list` command or any querying of projects and features.
- A dry-run mode.
- Any command that cuts tickets from a spec, or writes a spec.
- Publishing specs to an issue tracker.
- Template files loaded from disk.
- An automated test suite (a sequencing decision, not a design exclusion).

## Further Notes

- `.design/` is hidden from plain `ls` but its contents are hand-edited. This
  is deliberate: the folder is kept out of the way of code at the project
  root.
- `0001-init` is a placeholder, not a policy: a project with a single unnamed
  feature is expected, and `spec.md` inside it is where the project's purpose
  gets written down.
- The first feature is `0001` in four digits, matching the ADR file naming
  beside it. The two counters are independent; do not couple them.
- The theme of this scope is containers, not content. Every decision resolves
  to "the scaffolder creates the empty thing and stops".
