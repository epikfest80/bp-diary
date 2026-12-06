from datetime import date, datetime, timedelta

import pytest

from bp_diary import (InvalidMeasurementError, Measurement, NoMeasurementsError, Patient,
                      PressureDiary)

NOW = datetime(2026, 12, 7, 21, 0)


@pytest.fixture
def diary():
    return PressureDiary(Patient("Іваненко Петро", date(1961, 3, 14)))


def add(diary, systolic, diastolic, taken_at, now=NOW):
    return diary.add_measurement(systolic, diastolic, taken_at, now)


# ---------- юз-кейс 1: додати вимір
def test_add_measurement_stores_it(diary):
    m = diary.add_measurement(128, 82, datetime(2026, 12, 7, 8, 0), NOW, pulse=72)
    assert m == Measurement(128, 82, datetime(2026, 12, 7, 8, 0), 72)
    assert diary.measurements == (m,)
    assert not m.is_flagged


def test_measurements_are_kept_in_time_order(diary):
    late = add(diary, 130, 85, datetime(2026, 12, 7, 8, 0))
    early = add(diary, 125, 80, datetime(2026, 12, 6, 8, 0))
    assert diary.measurements == (early, late)


# ---------- юз-кейс 2: середній тиск за тиждень
def test_weekly_average_uses_only_last_seven_days(diary):
    add(diary, 120, 80, NOW - timedelta(days=1))
    add(diary, 150, 95, NOW - timedelta(days=3))
    add(diary, 131, 83, NOW - timedelta(days=6))
    add(diary, 190, 110, NOW - timedelta(days=9))          # поза тижнем
    avg = diary.weekly_average(NOW)
    assert (avg.systolic, avg.diastolic, avg.count) == (133.7, 86.0, 3)
    assert (avg.start, avg.end) == (NOW - timedelta(days=7), NOW)
    assert not avg.is_flagged


def test_weekly_average_above_limit_is_flagged(diary):
    add(diary, 150, 92, NOW - timedelta(days=1))
    add(diary, 144, 88, NOW - timedelta(days=2))
    assert diary.weekly_average(NOW).is_flagged


def test_weekly_average_without_measurements_raises(diary):
    add(diary, 120, 80, NOW - timedelta(days=30))
    with pytest.raises(NoMeasurementsError):
        diary.weekly_average(NOW)


def test_week_boundary_exactly_seven_days_is_included(diary):
    add(diary, 120, 80, NOW - timedelta(days=7))
    add(diary, 180, 100, NOW - timedelta(days=7, minutes=1))   # на хвилину раніше — поза тижнем
    avg = diary.weekly_average(NOW)
    assert (avg.systolic, avg.diastolic, avg.count) == (120.0, 80.0, 1)


# ---------- юз-кейс 3: позначені виміри
def test_flagged_measurements_returns_only_above_limit(diary):
    add(diary, 128, 82, NOW - timedelta(days=4))
    high = add(diary, 152, 94, NOW - timedelta(days=3))
    dia_only = add(diary, 138, 92, NOW - timedelta(days=2))
    sys_only = add(diary, 146, 89, NOW - timedelta(days=1))
    assert diary.flagged_measurements() == [high, dia_only, sys_only]


# ---------- правило 140/90: граничні значення
@pytest.mark.parametrize("systolic, diastolic, flagged", [
    (140, 90, False),     # рівно 140/90 — не «понад», не позначається
    (141, 90, True),
    (140, 91, True),
    (139, 89, False),
])
def test_limit_140_90_boundary(diary, systolic, diastolic, flagged):
    m = add(diary, systolic, diastolic, NOW - timedelta(hours=1))
    assert m.is_flagged is flagged
    assert (m in diary.flagged_measurements()) is flagged


# ---------- порушення: вимір, який неможливо оцінити за правилом
@pytest.mark.parametrize("systolic, diastolic", [
    (85, 120),      # систолічний не більший за діастолічний
    (120, 120),
    (40, 30),       # нижче фізіологічних меж
    (310, 100),
    (150, 210),
])
def test_impossible_values_are_rejected(diary, systolic, diastolic):
    with pytest.raises(InvalidMeasurementError):
        add(diary, systolic, diastolic, NOW - timedelta(hours=1))
    assert diary.measurements == ()


def test_future_measurement_is_rejected(diary):
    with pytest.raises(InvalidMeasurementError, match="ще не настав"):
        add(diary, 130, 85, NOW + timedelta(minutes=1))


def test_measurement_exactly_now_is_accepted(diary):
    assert add(diary, 130, 85, NOW).taken_at == NOW
