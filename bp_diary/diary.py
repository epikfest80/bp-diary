"""Щоденник тиску пацієнта: додавання вимірів, середній тиск за тиждень, позначені виміри."""
from datetime import datetime, timedelta

from .models import Measurement, Patient, WeeklyAverage

WEEK = timedelta(days=7)
SYSTOLIC_RANGE = (50, 300)    # фізіологічно можливі межі, мм рт. ст.
DIASTOLIC_RANGE = (30, 200)


class DiaryError(Exception):
    """Базовий виняток щоденника."""


class InvalidMeasurementError(DiaryError, ValueError):
    """Вимір неможливо оцінити за правилом 140/90: неможливі значення або час у майбутньому."""


class NoMeasurementsError(DiaryError, LookupError):
    """За тиждень немає жодного виміру, середнє не визначене."""


class PressureDiary:
    """Щоденник тиску одного пацієнта. Поточний час `now` передається параметром."""

    def __init__(self, patient: Patient):
        self.patient = patient
        self._measurements: list[Measurement] = []

    @property
    def measurements(self) -> tuple[Measurement, ...]:
        """Усі виміри в хронологічному порядку."""
        return tuple(sorted(self._measurements, key=lambda m: m.taken_at))

    # Юз-кейс 1
    def add_measurement(self, systolic: int, diastolic: int, taken_at: datetime, now: datetime,
                        pulse: int | None = None) -> Measurement:
        lo, hi = SYSTOLIC_RANGE
        if not lo <= systolic <= hi:
            raise InvalidMeasurementError(f"систолічний тиск {systolic} поза межами {lo}–{hi} мм рт. ст.")
        lo, hi = DIASTOLIC_RANGE
        if not lo <= diastolic <= hi:
            raise InvalidMeasurementError(f"діастолічний тиск {diastolic} поза межами {lo}–{hi} мм рт. ст.")
        if systolic <= diastolic:
            raise InvalidMeasurementError(
                f"систолічний тиск {systolic} має бути більшим за діастолічний {diastolic}")
        if taken_at > now:
            raise InvalidMeasurementError(f"час виміру {taken_at:%Y-%m-%d %H:%M} ще не настав")
        if pulse is not None and not 20 <= pulse <= 250:
            raise InvalidMeasurementError(f"пульс {pulse} поза межами 20–250 уд./хв")
        measurement = Measurement(systolic, diastolic, taken_at, pulse)
        self._measurements.append(measurement)
        return measurement

    # Юз-кейс 2
    def weekly_average(self, now: datetime) -> WeeklyAverage:
        """Середній тиск за останні 7 днів: виміри з now − 7 діб до now включно."""
        start = now - WEEK
        week = [m for m in self._measurements if start <= m.taken_at <= now]
        if not week:
            raise NoMeasurementsError(
                f"немає вимірів за період {start:%Y-%m-%d %H:%M} – {now:%Y-%m-%d %H:%M}")
        n = len(week)
        return WeeklyAverage(
            systolic=round(sum(m.systolic for m in week) / n, 1),
            diastolic=round(sum(m.diastolic for m in week) / n, 1),
            count=n, start=start, end=now,
        )

    # Юз-кейс 3
    def flagged_measurements(self) -> list[Measurement]:
        """Виміри понад 140/90 у хронологічному порядку."""
        return [m for m in self.measurements if m.is_flagged]
