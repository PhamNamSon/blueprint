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
└── (your code)
```

## Install

Requires Python 3.10 or newer. No third-party dependencies.

```bash
pip install --user -e .
```

This puts the `blueprint` command on your `PATH`.

## Usage

```text
blueprint init <project_name> [feature] [--location <parent>]
```

- `<project_name>` — the project directory to create (required).
- `feature` — optional name for the first feature. Defaults to `init`, which
  creates `.design/features/0001-init/`.
- `--location <parent>` — parent directory to create the project in. Defaults
  to `/run/media/namson/workspace/personal`.

The first feature is always numbered `0001`. Each feature directory holds a
0-byte `spec.md` and an empty `tickets/` directory; the tool creates the
containers and never writes into them.

### Examples

```bash
# In the default parent
blueprint init my-project

# Somewhere else, with a named first feature
blueprint init my-project my-feature --location ~/work
```

On success, one line is printed and the exit code is `0`:

```text
create project 'my-project' at /run/media/namson/workspace/personal/my-project
```

## Behaviour

- The parent must already exist; the tool never creates the parent chain.
- `init` refuses if anything already exists at the target path — a directory,
  file, or symlink (dangling or not).
- If a write fails partway through, everything this run created is removed and
  the command exits `1`.
- No git, no subprocess calls, no configuration files.

### Exit codes

| Code | Meaning |
|------|---------|
| `0`  | Success |
| `1`  | State error: parent missing, target exists, filesystem failure |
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
| `layout.py` | the one place that knows the `.design/` tree |
| `scaffold.py` | creates the project directory and its containers |
| `errors.py` | the scaffold error type |

Run without installing:

```bash
PYTHONPATH=src python -m blueprint.cli init my-project --location /tmp
```

The `feature` subcommand is designed but not built yet; see
`.design/features/0002-location-default-parent/spec.md` for the `init` scope.
