from datetime import datetime
from decimal import Decimal
from functools import wraps

from exceptions import (
    CarAlreadyParkedError,
    CarNotFoundError,
    InsufficientPaymentError,
    InvalidInputError,
    ParkingError,
)
from models import Car, ParkingRecord
from validators import (
    parse_car_identity,
    parse_datetime,
    parse_frequent_number,
    parse_money,
)


def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ParkingError as error:
            print(f"Error: {error}")

    return wrapper


class ParkingSystem:
    def __init__(self, storage, calculator):
        self.storage = storage
        self.calculator = calculator

    def run(self):
        actions = {
            "1": self.park, "park": self.park,
            "2": self.pickup, "pickup": self.pickup,
            "3": self.history, "history": self.history,
        }
        while True:
            print("\n===== PARKING SYSTEM =====")
            print("1. park\n2. pickup\n3. history\n4. exit")
            choice = input("Your choice: ").strip().lower()
            if choice in ("4", "exit"):
                print("Goodbye!")
                return
            action = actions.get(choice)
            if action:
                action()
            else:
                print("Error: Please choose 1, 2, 3 or 4.")

    @handle_errors
    def park(self):
        arrival = parse_datetime(input("Arrival time (YYYY-MM-DD HH:MM): "))
        identity = parse_car_identity(input("Car identity: "))
        number = parse_frequent_number(
            input("Frequent parking number (Enter to skip): ")
        )

        car = self.storage.find_car(identity) or Car(identity)
        if car.active_record:
            raise CarAlreadyParkedError(f"Car {identity} is already parked.")

        car.records.append(ParkingRecord(arrival, number))
        self.storage.save_car(car)
        print(f"Car {identity} is parked.")

    @handle_errors
    def pickup(self):
        identity = parse_car_identity(input("Car identity: "))
        car = self.storage.find_car(identity)
        record = car.active_record if car else None
        if record is None:
            raise CarNotFoundError(f"Car {identity} is not in the car park.")

        leave = self._ask_leave_time()
        if leave <= record.arrival:
            raise InvalidInputError("Leave time must be after arrival time.")

        fee = self.calculator.calculate(
            record.arrival, leave, has_discount=record.frequent_number is not None
        )
        print(f"Parking price: ${fee:.2f}")

        used_credit = min(car.credit, fee)
        amount_due = fee - used_credit
        if used_credit:
            print(f"Credits used: ${used_credit:.2f}")
            print(f"Amount due: ${amount_due:.2f}")
        payment = self._ask_payment(amount_due)

        record.leave = leave
        record.fee = fee
        car.credit = car.credit - used_credit + payment - amount_due
        self.storage.save_car(car)
        print(f"Payment successful. Available credits: ${car.credit:.2f}")

    @handle_errors
    def history(self):
        identity = parse_car_identity(input("Car identity: "))
        car = self.storage.find_car(identity)
        if car is None:
            raise CarNotFoundError(f"No history found for car {identity}.")
        print(f"History exported to {self.storage.export_history(car)}")

    @staticmethod
    def _ask_leave_time():
        text = input("Leave time (YYYY-MM-DD HH:MM, Enter for now): ")
        if text.strip():
            return parse_datetime(text)
        return datetime.now().replace(second=0, microsecond=0)

    @staticmethod
    def _ask_payment(amount_due):
        if amount_due == 0:
            return Decimal("0.00")
        payment = parse_money(input("Payment amount: "))
        if payment < amount_due:
            raise InsufficientPaymentError(
                f"Payment must be at least ${amount_due:.2f}."
            )
        return payment
