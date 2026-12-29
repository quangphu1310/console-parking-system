from datetime import timedelta
from decimal import ROUND_UP, Decimal

DAY = "day"
EVENING = "evening"
NIGHT = "night"

DAY_RATES = {
    0: (2, Decimal("10.00")),
    1: (2, Decimal("10.00")),
    2: (2, Decimal("10.00")),
    3: (2, Decimal("10.00")),
    4: (2, Decimal("10.00")),
    5: (4, Decimal("3.00")),
    6: (8, Decimal("2.00")),
}
EVENING_RATE = Decimal("5.00")
NIGHT_PRICE = Decimal("20.00")
EXCEED_MULTIPLIER = 2

DISCOUNT_FACTORS = {
    DAY: Decimal("0.9"),
    EVENING: Decimal("0.5"),
    NIGHT: Decimal("0.5"),
}


def split_periods(arrival, leave):
    current = arrival
    while current < leave:
        midnight = current.replace(hour=0, minute=0, second=0, microsecond=0)
        if current.hour < 8:
            name, end = NIGHT, midnight + timedelta(hours=8)
        elif current.hour < 17:
            name, end = DAY, midnight + timedelta(hours=17)
        else:
            name, end = EVENING, midnight + timedelta(days=1)

        end = min(end, leave)
        yield name, current, end
        current = end


def count_hours(start, end):
    full_hours, remainder = divmod(end - start, timedelta(hours=1))
    return full_hours + 1 if remainder else full_hours


class PriceCalculator:
    def calculate(self, arrival, leave, has_discount=False):
        total = Decimal("0")
        for name, start, end in split_periods(arrival, leave):
            fee = self.period_fee(name, start, end)
            if has_discount:
                fee *= DISCOUNT_FACTORS[name]
            total += fee
        return total.quantize(Decimal("0.01"), rounding=ROUND_UP)

    def period_fee(self, name, start, end):
        if name == NIGHT:
            return NIGHT_PRICE

        hours = count_hours(start, end)
        if name == EVENING:
            return hours * EVENING_RATE

        max_stay, rate = DAY_RATES[start.weekday()]
        normal = min(hours, max_stay)
        exceed = hours - normal
        return normal * rate + exceed * rate * EXCEED_MULTIPLIER
