from pathlib import Path

from app import ParkingSystem
from pricing import PriceCalculator
from storage import Storage


def main():
    data_folder = Path(__file__).parent / "data"
    system = ParkingSystem(Storage(data_folder), PriceCalculator())
    try:
        system.run()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
