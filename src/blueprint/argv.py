from .errors import UsageError


def reorder(argv: list[str]) -> list[str]:
    """Move options before the positionals so positional count is stable.

    Keeps the subcommand name first, then every option token, then the
    positionals in the order given. Every option must be written
    --flag=value; a -- token without '=' or with an empty value raises
    UsageError, except --help.
    """
    if not argv:
        return argv
    options: list[str] = []
    positionals: list[str] = []
    i = 1
    while i < len(argv):
        token = argv[i]
        if token.startswith("--") and token != "--help":
            name, sep, value = token.partition("=")
            if not sep or not value:
                raise UsageError(
                    f"option {name} requires a value (write {name}=<value>)"
                )
            options.append(token)
        elif token.startswith("-") and token != "-":
            options.append(token)
        else:
            positionals.append(token)
        i += 1
    return [argv[0], *options, *positionals]
