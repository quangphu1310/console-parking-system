import io
import tempfile
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from app import ParkingSystem
from exceptions import InvalidInputError
from pricing import PriceCalculator, split_periods
from storage import Storage
from validators import (
    parse_car_identity,
    parse_datetime,
    parse_frequent_number,
    parse_money,
)


class PricingTest(unittest.TestCase):
    def price(self, arrival, leave, discount=False):
        return PriceCalculator().calculate(
            parse_datetime(arrival), parse_datetime(leave), discount
        )

    def test_case_1(self):
        fee = self.price("2023-11-10 08:00", "2023-11-12 19:30")
        self.assertEqual(fee, Decimal("347.00"))

    def test_case_2_with_discount(self):
        fee = self.price("2023-11-10 08:00", "2023-11-12 19:30", True)
        self.assertEqual(fee, Decimal("262.30"))

    def test_history_example(self):
        fee = self.price("2023-11-15 08:00", "2023-11-15 09:30")
        self.assertEqual(fee, Decimal("20.00"))

    def test_night_is_one_time_price(self):
        self.assertEqual(self.price("2023-11-10 01:00", "2023-11-10 02:00"), 20)
        self.assertEqual(self.price("2023-11-10 00:00", "2023-11-10 08:00"), 20)

    def test_split_periods(self):
        periods = split_periods(
            parse_datetime("2023-11-10 08:00"), parse_datetime("2023-11-12 19:30")
        )
        self.assertEqual(
            [name for name, _, _ in periods],
            ["day", "evening"] + ["night", "day", "evening"] * 2,
        )


class ValidatorTest(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(parse_car_identity(" 59c-12345 "), "59C-12345")
        self.assertEqual(parse_frequent_number("12343"), "12343")
        self.assertIsNone(parse_frequent_number(""))
        self.assertEqual(parse_money("50.46"), Decimal("50.46"))

    def test_invalid_values(self):
        cases = [
            (parse_car_identity, ["", "5C-12345", "59C12345", "59C-1234", "59C-123456"]),
            (parse_frequent_number, ["12344", "1234", "123433", "abcde", "00109", "00605"]),
            (parse_datetime, ["", "2023-13-01 08:00", "2023-11-10", "10/11/2023 08:00"]),
            (parse_money, ["", "abc", "-1", "NaN", "Infinity", "1.234"]),
        ]
        for parser, values in cases:
            for value in values:
                with self.subTest(parser=parser.__name__, value=value):
                    self.assertRaises(InvalidInputError, parser, value)


class SystemTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def run_app(self, *inputs):
        system = ParkingSystem(Storage(self.folder), PriceCalculator())
        output = io.StringIO()
        with patch("builtins.input", side_effect=[*inputs, "exit"]):
            with redirect_stdout(output):
                system.run()
        return output.getvalue()

    def test_full_flow_matches_example_file(self):
        self.run_app("park", "2023-11-10 08:00", "50A-12345", "")
        self.run_app("pickup", "50A-12345", "2023-11-12 19:30", "400")
        self.run_app("park", "2023-11-15 08:00", "50A-12345", "")
        output = self.run_app("pickup", "50A-12345", "2023-11-15 09:30")
        self.assertIn("Credits used: $20.00", output)

        self.run_app("history", "50A-12345")
        self.assertEqual(
            (self.folder / "50A-12345.txt").read_text(encoding="utf-8"),
            "Total payment: $367.00\n"
            "Available credits: $33.00\n"
            "Parked Dates:\n"
            "2023-11-10 08:00 - 2023-11-12 19:30 $347.00\n"
            "2023-11-15 08:00 - 2023-11-15 09:30 $20.00\n",
        )

    def test_errors_return_to_menu(self):
        self.assertIn("not in the car park", self.run_app("pickup", "50A-12345"))
        self.assertIn("No history", self.run_app("history", "50A-12345"))

        self.run_app("park", "2023-11-10 08:00", "50A-12345", "12343")
        output = self.run_app("park", "2023-11-10 09:00", "50A-12345", "")
        self.assertIn("already parked", output)

        output = self.run_app("pickup", "50A-12345", "2023-11-10 07:00")
        self.assertIn("after arrival", output)

        output = self.run_app("pickup", "50A-12345", "2023-11-12 19:30", "262.29")
        self.assertIn("at least $262.30", output)
        output = self.run_app("pickup", "50A-12345", "2023-11-12 19:30", "262.30")
        self.assertIn("Payment successful", output)

    def test_damaged_file(self):
        (self.folder / "parking_data.json").write_text("{oops", encoding="utf-8")
        self.assertIn("Cannot read data file", self.run_app("history", "50A-12345"))


if __name__ == "__main__":
    unittest.main()
