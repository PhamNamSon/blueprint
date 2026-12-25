from .errors import UsageError


def reorder(argv: list[str]) -> list[str]:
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
