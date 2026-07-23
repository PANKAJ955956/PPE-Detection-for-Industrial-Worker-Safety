class PPEException(Exception):
    """Base exception class for all application errors."""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class UserNotFoundError(PPEException):
    def __init__(self, message: str = "User account not found."):
        super().__init__(message, status_code=404)

class UserAlreadyExistsError(PPEException):
    def __init__(self, message: str = "User account username or email already registered."):
        super().__init__(message, status_code=400)

class CameraNotFoundError(PPEException):
    def __init__(self, message: str = "CCTV camera configuration not found."):
        super().__init__(message, status_code=404)

class ZoneNotFoundError(PPEException):
    def __init__(self, message: str = "Safety zone configuration not found."):
        super().__init__(message, status_code=404)

class WorkerNotFoundError(PPEException):
    def __init__(self, message: str = "Worker profile not found."):
        super().__init__(message, status_code=404)

class ViolationNotFoundError(PPEException):
    def __init__(self, message: str = "Violation log not found."):
        super().__init__(message, status_code=404)

class InvalidCredentialsError(PPEException):
    def __init__(self, message: str = "Incorrect username or password provided."):
        super().__init__(message, status_code=401)

class TokenExpiredError(PPEException):
    def __init__(self, message: str = "Authorization token has expired."):
        super().__init__(message, status_code=401)

class InvalidTokenError(PPEException):
    def __init__(self, message: str = "Could not validate credentials."):
        super().__init__(message, status_code=401)

class PermissionDeniedError(PPEException):
    def __init__(self, message: str = "User has insufficient permissions to perform this action."):
        super().__init__(message, status_code=403)
