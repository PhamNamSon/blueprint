# blueprint

Scaffold projects that keep their design record beside their code.

A **Project** is one flat directory: your code at the root, and one hidden
`.design/` folder holding the design record — architecture decisions,
features with their specs, and a glossary.

```text
<parent>/<project-name>/
├── .design/
│   ├── adr/
│   └── features/
│       └── 0001-init/
│           ├── spec.md
│           └── tickets/
├── .gitignore
├── README.md
└── (your code)
```

The directory arrives as a git repository: one commit on `main`, nothing
uncommitted.

## Install

Requires Python 3.10 or newer. No third-party dependencies.

```bash
pip install --user -e .
```

This puts the `blueprint` command on your `PATH`.

## Usage

```text
blueprint init <project_name> [feature] [--personal=<true|false>] [--location=<parent>]
```

- `<project_name>` — the project directory to create (required).
- `feature` — optional name for the first feature. Defaults to `init`, which
  creates `.design/features/0001-init/`.
- `--personal=<true|false>` — the project's **Mode**. `true` (the default)
  builds a **Personal project**; `false` a **Work project**. Only `true` and
  `false` are accepted; anything else exits `2`. `--personal false` works too.
- `--location=<parent>` — parent directory to create the project in. Defaults
  to `/run/media/namson/workspace/personal` for a personal project and
  `/run/media/namson/workspace/work` for a work project. `--location <parent>`
  works too.

The first feature is always numbered `0001`. Each feature directory holds a
0-byte `spec.md` and an empty `tickets/` directory; the tool creates the
containers and never writes into them.

Every project also gets `.design/config.yaml`, whose entire content is exactly
`type: personal\n` or `type: work\n` — the project's kind record.

At the project root, `init` writes a `README.md` containing exactly
`# <project_name>` and a 0-byte `.gitignore`, then runs `git init -b main`,
`git add -A`, and `git commit -m "init <project_name>"`.

In work mode `.design/` is appended to `.git/info/exclude` between `git init`
and `git add -A`, so the first commit contains no `.design/` path at all. The
exclusion stays local to the working copy: it never becomes a committed file,
so a clone of a work project is code-only.

### Examples

```bash
# In the default parent
blueprint init my-project

# Somewhere else, with a named first feature
blueprint init my-project my-feature --location=~/work
```

On success, one line is printed and the exit code is `0`:

```text
create project 'my-project' at /run/media/namson/workspace/personal/my-project
```

## Behaviour

- The parent must already exist; the tool never creates the parent chain.
- `init` refuses if anything already exists at the target path — a directory,
  file, or symlink (dangling or not).
- Every git step runs as an argv list, never through a shell; names with
  spaces, quotes, or `$` reach git unchanged.
- There is no preflight: a missing git or an unconfigured author identity is
  discovered by running the command. If any step fails — a write or a git
  call — everything this run created is removed and the command exits `1`,
  printing git's own error text.
- Rollback means a host without a git identity costs a full build before it
  fails. That is a deliberate trade; see `.design/adr/0003-git-init.md`.
- No GitHub, no network, no configuration files beyond the per-project
  `.design/config.yaml` that records the project's kind (ADR 0004).

### Exit codes

| Code | Meaning |
|------|---------|
| `0`  | Success |
| `1`  | State error: parent missing, target exists, filesystem or git failure |
| `2`  | Invalid call: missing arguments, unknown subcommand |

## Design record

The design work for this tool lives in `.design/`:

- `.design/GLOSSARY.md` — the vocabulary of the scaffolder and its layout.
- `.design/adr/` — architecture decisions.
- `.design/features/` — each feature's spec and its tickets.

## Development

Code lives in `src/blueprint/`:

| File | Responsibility |
|------|----------------|
| `cli.py` | argument parser, dispatch, default parent |
| `layout.py` | the one place that knows the project's on-disk shape, the default parent, and `config.yaml`'s content |
| `scaffold.py` | creates the project directory, its containers, the root files, and the first commit |
| `errors.py` | the scaffold error type |

Run without installing:

```bash
PYTHONPATH=src python -m blueprint.cli init my-project --location=/tmp
```

The `feature` subcommand is designed but not built yet. See
`.design/features/0003-git-init/spec.md` for the current `init` scope.

Tests live in `tests/` and use only the standard library:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```
