from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from validators import DATETIME_FORMAT


@dataclass
class ParkingRecord:
    arrival: datetime
    frequent_number: str | None = None
    leave: datetime | None = None
    fee: Decimal | None = None

    @property
    def is_active(self):
        return self.leave is None

    def to_dict(self):
        return {
            "arrival": self.arrival.strftime(DATETIME_FORMAT),
            "frequent_number": self.frequent_number,
            "leave": self.leave.strftime(DATETIME_FORMAT) if self.leave else None,
            "fee": str(self.fee) if self.fee is not None else None,
        }

    @classmethod
    def from_dict(cls, data):
        leave, fee = data["leave"], data["fee"]
        return cls(
            arrival=datetime.strptime(data["arrival"], DATETIME_FORMAT),
            frequent_number=data["frequent_number"],
            leave=datetime.strptime(leave, DATETIME_FORMAT) if leave else None,
            fee=Decimal(fee) if fee is not None else None,
        )


@dataclass
class Car:
    identity: str
    credit: Decimal = Decimal("0.00")
    records: list[ParkingRecord] = field(default_factory=list)

    @property
    def active_record(self):
        return next((r for r in self.records if r.is_active), None)

    @property
    def total_payment(self):
        return sum((r.fee for r in self.completed_records()), Decimal("0.00"))

    def completed_records(self):
        for record in self.records:
            if not record.is_active:
                yield record

    def to_dict(self):
        return {
            "credit": str(self.credit),
            "records": [record.to_dict() for record in self.records],
        }

    @classmethod
    def from_dict(cls, identity, data):
        return cls(
            identity=identity,
            credit=Decimal(data["credit"]),
            records=[ParkingRecord.from_dict(r) for r in data["records"]],
        )
