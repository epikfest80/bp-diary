"""Сутності щоденника тиску: пацієнт, вимір і середній тиск за тиждень."""
from dataclasses import dataclass
from datetime import date, datetime

# Правило варіанта: вимір понад 140/90 позначається.
# «Понад» — строго більше: систолічний > 140 або діастолічний > 90 мм рт. ст.
SYSTOLIC_LIMIT = 140
DIASTOLIC_LIMIT = 90


def exceeds_limit(systolic: float, diastolic: float) -> bool:
    """Чи перевищує тиск межу 140/90 (за будь-яким із двох показників)."""
    return systolic > SYSTOLIC_LIMIT or diastolic > DIASTOLIC_LIMIT


@dataclass(frozen=True)
class Patient:
    full_name: str
    birth_date: date


@dataclass(frozen=True)
class Measurement:
    """Один вимір тиску, мм рт. ст.; pulse — пульс, уд./хв, необовʼязковий."""
    systolic: int
    diastolic: int
    taken_at: datetime
    pulse: int | None = None

    @property
    def is_flagged(self) -> bool:
        return exceeds_limit(self.systolic, self.diastolic)


@dataclass(frozen=True)
class WeeklyAverage:
    """Середній тиск за 7 днів [start, end]; значення округлено до 0,1."""
    systolic: float
    diastolic: float
    count: int
    start: datetime
    end: datetime

    @property
    def is_flagged(self) -> bool:
        return exceeds_limit(self.systolic, self.diastolic)
