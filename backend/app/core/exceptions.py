from fastapi import HTTPException, status


class AIPlatformException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def raise_http_exception(message: str, status_code: int):
    raise HTTPException(status_code=status_code, detail=message)


class NotFoundError(AIPlatformException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class UnauthorizedError(AIPlatformException):
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, status_code=401)


class ForbiddenError(AIPlatformException):
    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, status_code=403)


class ValidationError(AIPlatformException):
    def __init__(self, message: str = "Validation error"):
        super().__init__(message, status_code=422)
