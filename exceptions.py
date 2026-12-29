class ParkingError(Exception):
    pass


class InvalidInputError(ParkingError):
    pass


class CarNotFoundError(ParkingError):
    pass


class CarAlreadyParkedError(ParkingError):
    pass


class InsufficientPaymentError(ParkingError):
    pass


class StorageError(ParkingError):
    pass
