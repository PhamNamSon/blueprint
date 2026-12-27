## Problem Statement

`blueprint` keeps a **Feature** and its **ADR** in two parallel places: a
directory under `features/` and a file under `adr/`, matched by number and
slug. Keeping those two lists in step costs a pairing invariant — two scans,
two maps, slug-agreement checks and refusal paths — and the invariant is still
easy to break by hand. In a **Context-rooted project** it is worse: the same
machinery repeats inside every context.

Every **Feature** also carries a `tickets/` directory the tool creates empty
and nothing ever fills.

The human wants one home per **Feature**, with its design documents side by
side, and no second list to agree with.

## Solution

A **Feature** becomes one numbered folder under `adr/`, holding both of its
documents:

- a plain **Project**: `.design/adr/<xxxx>-<feature-name>/{adr.md, spec.md}`
- a **Context-rooted project**: each context's `adr/` holds the same
  `<xxxx>-<feature-name>/{adr.md, spec.md}`

`features/` and `tickets/` are no longer created anywhere, and **Tickets** is
dropped from the vocabulary. Each scope keeps one four-digit counter: the
highest number among the folders in its `adr/`, plus one. There is no pairing
check left to fail — a **Feature** owns its **ADR** and its **Spec** by living
in the same folder.

Checks become advisory: a scan that finds an incomplete or malformed folder
warns and the run continues, so a hand-damaged tree never blocks creating the
next feature. Root `.design/adr/` in a **Context-rooted project** stays
hand-written system-wide `.md` files, never scanned.

Commands and their arguments are unchanged: `init`, `feature` and `context`
produce the new shape. Old-shape trees are not detected or migrated.

Recorded in `adr/0005-merged-feature-folders.md`.

## User Stories

1. As a `blueprint` user, I want a plain **Project** to get
   `.design/adr/0001-<name>/` holding `adr.md` and `spec.md`, so that a
   feature's decision record and spec live together.
2. As a `blueprint` user, I want no `.design/features/` directory in a new
   project, so that there is one home per feature.
3. As a `blueprint` user, I want no `tickets/` directory created in a feature
   folder, so that the tool does not create containers it never uses.
4. As a `blueprint` user, I want `blueprint init p` to keep creating a plain
   project whose first feature is `0001-init/`, so that my existing habit
   works.
5. As a `blueprint` user, I want `blueprint init p myfeat` to place the first
   feature at `.design/adr/0001-myfeat/`, so that the named first feature
   follows the new shape.
6. As a `blueprint` user, I want `blueprint init p ctx myfeat` to create
   `.design/contexts/ctx/adr/0001-myfeat/{adr.md, spec.md}` and no
   `contexts/ctx/features/`, so that a context-rooted project starts in the
   new shape.
7. As a `blueprint` user, I want the 3-arg init to keep planting
   `.design/adr/0001-init.md` as a loose hand-owned file, so that the
   system-wide log keeps its conventional opening record.
8. As a `blueprint` user, I want the 3-arg init to keep creating
   `contexts/<ctx>/GLOSSARY.md` and an empty `contexts/<ctx>/adr/`, so that
   the context is complete on day one.
9. As a `blueprint` user, I want `blueprint feature p foo` to add
   `.design/adr/<next>-foo/{adr.md, spec.md}` in a plain project, so that
   adding a feature stays one command.
10. As a `blueprint` user, I want `blueprint feature p ctx foo` to add
    `contexts/ctx/adr/<next>-foo/{adr.md, spec.md}`, so that context features
    are context-local.
11. As a `blueprint` user, I want the next number to be the highest number
    among the folders in that scope's `adr/` plus one, so that numbering needs
    only one list.
12. As a `blueprint` user, I want gaps in numbering to be accepted and never
    filled, so that numbering stays honest.
13. As a `blueprint` user, I want duplicate slugs to stay allowed (only the
    number matters), so that the number remains the identity.
14. As a `blueprint` user, I want each context's counter to start at `0001`
    independently, so that ordering and billing both begin at `0001`.
15. As a `blueprint` user, I want `blueprint context p ctx` to create
    `contexts/ctx/` with `GLOSSARY.md` and an empty `adr/`, so that a new
    context has one home for features.
16. As a `blueprint` user, I want `blueprint context p ctx firstfeat` to also
    create `contexts/ctx/adr/0001-firstfeat/{adr.md, spec.md}`, so that a new
    context can start with a feature.
17. As a `blueprint` user, I want `context` and `feature` to keep their current
    positional and flag arguments, so that no caller has to change.
18. As a `blueprint` user, I want `feature` on a context-rooted project with
    only two positionals to keep refusing, so that a context is never guessed.
19. As a `blueprint` user, I want `context` to refuse if the context directory
    already exists, so that I cannot overwrite a context.
20. As a `blueprint` user, I want `context` to refuse on a plain project, so
    that the two tree shapes never mix.
21. As a `blueprint` user, I want a `feature` or `context` run that finds a
    folder missing `adr.md` or `spec.md` to print a warning but still create
    the next feature folder, so that a hand-damaged tree never blocks work.
22. As a `blueprint` user, I want a malformed entry in a scope's `adr/` (not a
    `<4 digits>-<slug>` directory, or not a directory at all) to warn and be
    skipped, so that the run continues and I am told about it.
23. As a `blueprint` user, I want root `.design/adr/` in a context-rooted
    project to be never scanned when creating a context or a feature, so that
    I can number system-wide decisions by hand.
24. As a `blueprint` user, I want creation to roll back only the folder it
    just created if any write fails, so that a failed run never deletes a
    pre-existing folder or leaves a partial new one.
25. As a `blueprint` user, I want a failed `init` to keep removing the whole
    project directory, so that no half-built project remains.
26. As a `blueprint` user, I want `init`'s git sequence (commit on `main`,
    `.design/` excluded in work mode) to keep working with the new tree, so
    that mode behaviour is unchanged.
27. As a `blueprint` user, I want `config.yaml`, `README.md`, `.gitignore` to
    be written as they are today, so that nothing else in `init` changes.
28. As a `blueprint` user, I want `context` and `feature` to keep printing
    their one-line success messages, so that output stays predictable.
29. As a `blueprint` user, I want missing required arguments to keep exiting
    `2`, and state errors to keep exiting `1` on stderr, so that error
    conventions hold.
30. As a `blueprint` user, I want `context` and `feature` to keep resolving
    the project by leaves or `--location`, so that project resolution is the
    same everywhere.
31. As a `blueprint` user, I want `context` and `feature` never to touch git or
    read `config.yaml`, so that layout commands stay pure writes.
32. As a `blueprint` user, I want an old-shape tree (one with `features/` or
    flat `.md` files in `adr/`) to be left alone — not detected, not migrated
    — so that the tool has one shape to care about.
33. As a `blueprint` user, I want a warning to be informational only (no exit
    code change), so that scripts relying on exit codes keep working.

## Implementation Decisions

- **Layout module** owns the new paths: a feature folder
  `<adr-dir>/<xxxx>-<name>/`, its `adr.md`, its `spec.md`; the `adr.md` name and
  the removal of `features/`, `tickets/`, and the paired-ADR path helpers. The
  context and plain scopes share these helpers; root `adr/` keeps the loose
  `.md` helper it already has.
- **Numbering module**: one scan per scope's `adr/` (directories matching
  `<4 digits>-<slug>`), returning `{number: slug}` plus warnings. The
  two-map pairing check (`check_pairing`, cross-slug agreement, "has no ADR"
  / "has no feature") is removed. `next_number` = max + 1 over the scanned
  folder numbers, formatted to four digits, gaps never filled.
- **Advisory validation**: an entry in `adr/` that is not a directory, or whose
  name does not match `<4 digits>-<slug>`, or a folder missing `adr.md` or
  `spec.md`, produces a warning line. None of these refuse the command.
  Placement of warning output (stderr) and exact wording are left to
  implementation; they are informational and do not change exit codes.
- **`feature` command**: resolves the project as today; verifies
  `.design/` exists; for the context form verifies the context exists; scans
  the scope's `adr/` for the next number; creates the folder and both files
  atomically from the caller's view (on any `OSError`, removes only the
  newly created folder and raises `ScaffoldError`).
- **`context` command**: creates `GLOSSARY.md` and `adr/`; with a feature name
  creates `adr/0001-<name>/` with both files. No `features/` directory.
  Rolls back only `contexts/<ctx>/` on failure.
- **`init`**: plain form creates `adr/0001-<name>/{adr.md, spec.md}`; no
  `features/`. Context-rooted form creates the root `adr/0001-init.md`
  (unchanged), `contexts/<ctx>/GLOSSARY.md`, `contexts/<ctx>/adr/`, and
  `contexts/<ctx>/adr/0001-<name>/{adr.md, spec.md}`. `config.yaml`, README,
  `.gitignore`, git init/commit/exclude sequence unchanged.
- **Shape guards unchanged**: `context` and 3-positional `feature` require
  `.design/contexts/`; 2-positional `feature` on a context-rooted project
  refuses; unknown context refuses without creating.
- **No new command** (no `adr` command). The ADR has no independent lifecycle.
- **CLI arguments unchanged** for `init`, `feature`, `context`; only help
  strings that mention `features/` or `tickets/` are updated.
- **Vocabulary**: **Tickets** removed from `GLOSSARY.md`; **Feature**
  redefined as the numbered folder under `adr/`; **ADR** as its `adr.md`;
  **Spec** as its sibling `spec.md`; **Design** and **Context** no longer
  mention `features/`.

## Testing Decisions

- **What a good test is here.** Observable behaviour only: exit codes, which
  paths exist, exact bytes of created files, warning presence on stderr, and
  the single success line. No tests of private helpers or module structure.
- **One seam: the command line**, invoked in-process as an argv list against a
  fresh temporary `--location` parent. All of the above is observable there.
- **Modified modules** (all via the CLI seam): layout, numbering, feature,
  context, project, cli.
- **Prior art**: the existing init/feature/context tests (standard-library
  `unittest`, temporary directories, controlled git identity, two-leaf cases).
- New/updated tests cover: the new plain and context-rooted trees byte-for-byte;
  absence of `features/` and `tickets/`; next-number from folder max + 1 with
  gaps; duplicate slugs; per-context counters; `context` create/refuse/rollback
  in the new shape; warning-not-refusal on an incomplete folder and on a
  malformed entry; root `adr/` never scanned in a context-rooted project;
  rollback leaving pre-existing folders untouched; unchanged exit codes and
  success lines.

## Out of Scope

- Detecting or migrating old-shape trees (this repo is hand-fixed separately).
- An `adr` command or any per-document lifecycle for `adr.md` vs `spec.md`.
- `GLOSSARY-MAP.md`, `GLOSSARY.md` contents, system-wide ADR numbering.
- A `status`/`list` command or reading `config.yaml`.
- Name validation, auto-repair, any git work from `context`/`feature`.
- Changing CLI arguments or adding flags.

## Further Notes

- Supersedes the pairing invariant of `adr/0002-feature-command.md` and the
  per-scope pairing of `adr/0003-contexts.md`; their per-context numbering and
  shape guards remain.
- One directory name, two contents: root `adr/` in a context-rooted project
  holds hand-written `.md` files; plain and context `adr/` hold feature
  folders.
- An incomplete folder still counts toward the counter if its name matches
  `<4 digits>-<slug>`; a malformed name (e.g. `7-broken`) is skipped with a
  warning, so the next feature may reuse its number — accepted by decision:
  the warning names the skipped entry and the run proceeds.
- Glossary terms updated: **Feature**, **ADR**, **Spec**, **Design**,
  **Context**; **Tickets** deleted.

Triage: ready-for-agent
