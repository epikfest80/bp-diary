"""Демонстрація трьох юз-кейсів модуля «Щоденник тиску» (варіант 12)."""
from datetime import date, datetime, timedelta

from bp_diary import InvalidMeasurementError, NoMeasurementsError, Patient, PressureDiary


def show(m) -> str:
    mark = "  ⚠ понад 140/90" if m.is_flagged else ""
    pulse = f", пульс {m.pulse}" if m.pulse is not None else ""
    return f"{m.taken_at:%d.%m.%Y %H:%M}  {m.systolic}/{m.diastolic}{pulse}{mark}"


def main() -> None:
    now = datetime(2026, 12, 7, 21, 0)          # поточний час передається в модуль параметром
    diary = PressureDiary(Patient("Іваненко Петро Миколайович", date(1961, 3, 14)))
    print(f"Щоденник тиску: {diary.patient.full_name}\n")

    print("Юз-кейс 1. Додати вимір")
    readings = [
        (128, 82, 7, 8, 72), (135, 88, 6, 20, 75), (152, 94, 5, 8, 80), (140, 90, 4, 21, 77),
        (131, 84, 3, 8, 70), (146, 89, 2, 20, 79), (138, 92, 1, 8, 74), (126, 80, 0, 8, 68),
        (165, 101, 9, 8, 85),   # 9 діб тому: не потрапляє в тиждень
    ]
    for sys_, dia, days_ago, hour, pulse in readings:
        taken = (now - timedelta(days=days_ago)).replace(hour=hour, minute=0)
        print("  додано:", show(diary.add_measurement(sys_, dia, taken, now, pulse)))
    for sys_, dia, taken in [(85, 120, now - timedelta(hours=1)), (130, 85, now + timedelta(hours=2))]:
        try:
            diary.add_measurement(sys_, dia, taken, now)
        except InvalidMeasurementError as exc:
            print(f"  відхилено {sys_}/{dia} ({taken:%d.%m %H:%M}): {exc}")

    print("\nЮз-кейс 2. Середній тиск за тиждень")
    avg = diary.weekly_average(now)
    verdict = "понад 140/90" if avg.is_flagged else "у межах 140/90"
    print(f"  {avg.start:%d.%m.%Y %H:%M} – {avg.end:%d.%m.%Y %H:%M}: "
          f"{avg.systolic}/{avg.diastolic} за {avg.count} вимірами ({verdict})")
    try:
        diary.weekly_average(datetime(2026, 1, 15, 12, 0))
    except NoMeasurementsError as exc:
        print(f"  тиждень до 15.01.2026: {exc}")

    print("\nЮз-кейс 3. Позначені виміри (понад 140/90)")
    for m in diary.flagged_measurements():
        print("  ", show(m))


if __name__ == "__main__":
    main()
