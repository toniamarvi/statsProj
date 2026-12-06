"""Domain errors. app/main.py maps them to HTTP status codes."""


class NotFound(Exception):
    pass


class BadRequest(Exception):
    """The request is invalid. The message is shown to the coach."""


class Conflict(Exception):
    """The request can't be done in the current state. The message is shown to the coach."""
