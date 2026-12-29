import json
from decimal import InvalidOperation
from pathlib import Path

from exceptions import StorageError
from models import Car
from validators import DATETIME_FORMAT


class Storage:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.data_file = self.folder / "parking_data.json"

    def find_car(self, identity):
        data = self._read()
        try:
            if identity not in data:
                return None
            return Car.from_dict(identity, data[identity])
        except (KeyError, TypeError, ValueError, InvalidOperation) as error:
            raise StorageError(f"Data file is damaged: {self.data_file}") from error

    def save_car(self, car):
        data = self._read()
        data[car.identity] = car.to_dict()
        text = json.dumps(data, indent=4)
        temp_file = self.data_file.with_suffix(".tmp")
        self._write(temp_file, text)
        try:
            temp_file.replace(self.data_file)
        except OSError as error:
            raise StorageError(f"Cannot write file: {error}") from error

    def export_history(self, car):
        lines = [
            f"Total payment: ${car.total_payment:.2f}",
            f"Available credits: ${car.credit:.2f}",
            "Parked Dates:",
        ]
        for record in car.completed_records():
            arrival = record.arrival.strftime(DATETIME_FORMAT)
            leave = record.leave.strftime(DATETIME_FORMAT)
            lines.append(f"{arrival} - {leave} ${record.fee:.2f}")

        path = self.folder / f"{car.identity}.txt"
        self._write(path, "\n".join(lines) + "\n")
        return path

    def _read(self):
        try:
            return json.loads(self.data_file.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as error:
            raise StorageError(f"Cannot read data file: {self.data_file}") from error

    def _write(self, path, text):
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        except OSError as error:
            raise StorageError(f"Cannot write file: {error}") from error
