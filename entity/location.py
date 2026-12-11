from dataclasses import dataclass
from math import hypot
@dataclass(frozen=True)
class Location:
    lat: float
    lon: float
    def distance_km(self, other):
        return round(hypot(self.lat - other.lat, self.lon - other.lon) * 111, 2)
    @staticmethod
    def for_id(number):
        return Location(12.90 + (number * 37 % 100) / 1000, 80.20 + (number * 53 % 100) / 1000)
