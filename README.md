# Console Parking System

A console application that manages a car park: park a car, pick it up and pay, and export its parking history.

## Run

Requires Python 3.10 or later. No external packages are needed.

```
python main.py
```

Run the tests, which include both sample cases from the assignment:

```
python -m unittest
```

## Features

| Option | Input | Result |
|---|---|---|
| `park` | Arrival time, car identity, frequent parking number (optional) | Saves the car to file |
| `pickup` | Car identity, leave time, payment amount | Shows the price, takes the payment, keeps any excess as credit |
| `history` | Car identity | Exports `<car_identity>.txt` |

Input formats:

- Time: `2023-06-18 18:30`
- Car identity: `59C-12345`
- Frequent parking number: 4 digits and a modulo 11 check digit, e.g. `12343`

Data and history files are saved in the `data/` folder, which is created automatically.

## Pricing

| Day | 08:00 - 17:00 | Max stay | 17:00 - midnight | Midnight - 08:00 |
|---|---|---|---|---|
| Monday - Friday | $10.00/h | 2 hours | $5.00/h | $20.00 one time |
| Saturday | $3.00/h | 4 hours | $5.00/h | $20.00 one time |
| Sunday | $2.00/h | 8 hours | $5.00/h | $20.00 one time |

- Each hour over the max stay costs double.
- A valid frequent parking number gives 10% off from 08:00 to 17:00 and 50% off at other times.

Sample: arrival `2023-11-10 08:00`, leave `2023-11-12 19:30`

| Frequent parking number | Price |
|---|---|
| None | $347.00 |
| `12343` | $262.30 |

## Assumptions

The assignment leaves these points open:

- Leave time is entered by the user. Leaving it empty uses the current time.
- Partial hours are rounded up within each time period.
- Available credits are deducted automatically from the next payment.
- A car that is already parked cannot be parked again.
- Total payment in the history file is the sum of parking fees, without overpaid amounts.

## Project structure

| File | Purpose | Concepts |
|---|---|---|
| `main.py` | Entry point | |
| `app.py` | Menu and the three options | Decorator (`handle_errors`) |
| `pricing.py` | Price calculation | Generator (`split_periods`), `Decimal`, dictionary, tuple |
| `models.py` | `Car` and `ParkingRecord` | Classes, `dataclass`, properties |
| `storage.py` | Reads and writes files | File handling, JSON |
| `validators.py` | Input validation | Regular expressions, `datetime` |
| `exceptions.py` | Custom exceptions | Inheritance |
| `test_parking.py` | Tests | `unittest` |
