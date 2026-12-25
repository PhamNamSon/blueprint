class ScaffoldError(Exception):
    """A state error: something on disk blocked the command."""


class UsageError(Exception):
    """An invalid call: bad arguments or a bad flag value."""
