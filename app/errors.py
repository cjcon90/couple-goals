class UserError(Exception):
    """A mistake the person can fix. The message is shown to them."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message
