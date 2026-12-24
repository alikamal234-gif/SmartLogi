class SDMSException(Exception):

    def __init__(self, message: str, status_code: int):
        self.message = message
        self.status_code = status_code

        super().__init__(message)


class UnauthorizedException(SDMSException):

    def __init__(self, message: str = "Non authentifié"):

        super().__init__(
            status_code=401,
            message=message
        )


class ForbiddenException(SDMSException):

    def __init__(self, message: str = "Accès interdit"):
        super().__init__(status_code=403, message=message)