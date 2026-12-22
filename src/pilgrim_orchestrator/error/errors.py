class PilgrimError(Exception):
    HTTP_CODE = 500
    ERROR_CODE = 0


class BadArgumentError(PilgrimError):
    HTTP_CODE = 400
    ERROR_CODE = 3


class NoDataFoundError(PilgrimError):
    HTTP_CODE = 400
    ERROR_CODE = 4


class NotFoundError(PilgrimError):
    HTTP_CODE = 404
    ERROR_CODE = 1


class UnauthorisedError(PilgrimError):
    HTTP_CODE = 403
    ERROR_CODE = 2
