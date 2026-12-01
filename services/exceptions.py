class NotFoundError(Exception):
    """El recurso solicitado no existe."""


class InvalidStateError(ValueError):
    """Estado no permitido."""