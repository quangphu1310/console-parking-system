import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from exceptions import InvalidInputError

DATETIME_FORMAT = "%Y-%m-%d %H:%M"
CAR_IDENTITY_PATTERN = re.compile(r"[0-9]{2}[A-Z]-[0-9]{5}")
FREQUENT_NUMBER_PATTERN = re.compile(r"[0-9]{5}")
CHECK_DIGIT_WEIGHTS = (5, 4, 3, 2)


def parse_datetime(text):
    try:
        return datetime.strptime(text.strip(), DATETIME_FORMAT)
    except ValueError:
        raise InvalidInputError(
            "Invalid time. Use the format YYYY-MM-DD HH:MM, e.g. 2023-06-18 18:30."
        ) from None


def parse_car_identity(text):
    identity = text.strip().upper()
    if not CAR_IDENTITY_PATTERN.fullmatch(identity):
        raise InvalidInputError("Invalid car identity. Example: 59C-12345.")
    return identity


def calculate_check_digit(digits):
    total = sum(int(d) * w for d, w in zip(digits, CHECK_DIGIT_WEIGHTS))
    return (11 - total % 11) % 11


def parse_frequent_number(text):
    number = text.strip()
    if not number:
        return None
    if (
        not FREQUENT_NUMBER_PATTERN.fullmatch(number)
        or calculate_check_digit(number[:4]) != int(number[4])
    ):
        raise InvalidInputError("Invalid frequent parking number.")
    return number


def parse_money(text):
    try:
        amount = Decimal(text.strip())
    except InvalidOperation:
        raise InvalidInputError("Invalid amount. Example: 50.46.") from None
    if not amount.is_finite() or amount < 0 or amount.as_tuple().exponent < -2:
        raise InvalidInputError("Invalid amount. Example: 50.46.")
    return amount
