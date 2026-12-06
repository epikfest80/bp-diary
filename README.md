# Щоденник тиску

Практикум 04 «Проєктування модуля», дисципліна «Принципи побудови програмних систем».
Варіант 12. Виконав студент гр. ЗК-41 Портной Артем.

## Модуль

Модуль медичної системи, у якому пацієнт веде щоденник артеріального тиску.

- **Сутності:** пацієнт (`Patient`), вимір (`Measurement`), щоденник (`PressureDiary`),
  середній тиск за тиждень (`WeeklyAverage`).
- **Правило:** вимір понад 140/90 позначається. «Понад» трактується строго: вимір
  позначається, якщо систолічний тиск більший за 140 **або** діастолічний більший за 90 мм рт. ст.
  Вимір рівно 140/90 не позначається.
- **Юз-кейси:**
  1. Додати вимір — `PressureDiary.add_measurement(systolic, diastolic, taken_at, now, pulse=None)`.
  2. Показати середній тиск за тиждень — `PressureDiary.weekly_average(now)`: середнє за виміри
     від `now − 7 діб` до `now` включно, округлене до 0,1.
  3. Показати позначені виміри — `PressureDiary.flagged_measurements()`.

Саме правило 140/90 лише позначає вимір і не може бути «порушене». Щоб його можна було
застосувати, щоденник приймає тільки виміри, які мають сенс оцінювати. Інакше він кидає
`InvalidMeasurementError`:

- систолічний тиск поза межами 50–300 мм рт. ст., діастолічний — поза 30–200;
- систолічний не більший за діастолічний (наприклад, переплутані місцями 85/120);
- час виміру пізніший за поточний (`taken_at > now`).

Якщо за тиждень немає жодного виміру, середнє не визначене, і `weekly_average` кидає
`NoMeasurementsError`. Обидва винятки наслідують `DiaryError`.

Класи модуля нічого не друкують і не читають з клавіатури. Поточні дата і час передаються
параметром `now`, класи не викликають `datetime.now()`.

## Діаграма класів

![Діаграма класів](docs/class_diagram.png)

Вихідний текст діаграми — [`docs/class_diagram.mmd`](docs/class_diagram.mmd):

```mermaid
classDiagram
    direction LR
    class Patient {
        +full_name: str
        +birth_date: date
    }
    class Measurement {
        +systolic: int
        +diastolic: int
        +taken_at: datetime
        +pulse: int | None
        +is_flagged() bool
    }
    class PressureDiary {
        +patient: Patient
        -_measurements: list~Measurement~
        +measurements() tuple~Measurement~
        +add_measurement(systolic, diastolic, taken_at, now, pulse) Measurement
        +weekly_average(now) WeeklyAverage
        +flagged_measurements() list~Measurement~
    }
    class WeeklyAverage {
        +systolic: float
        +diastolic: float
        +count: int
        +start: datetime
        +end: datetime
        +is_flagged() bool
    }
    class DiaryError {
        <<exception>>
    }
    class InvalidMeasurementError {
        <<exception>>
    }
    class NoMeasurementsError {
        <<exception>>
    }
    PressureDiary "1" --> "1" Patient : веде для
    PressureDiary "1" *-- "0..*" Measurement : містить
    PressureDiary ..> WeeklyAverage : створює
    PressureDiary ..> InvalidMeasurementError : кидає
    PressureDiary ..> NoMeasurementsError : кидає
    DiaryError <|-- InvalidMeasurementError
    DiaryError <|-- NoMeasurementsError
```

| Звʼязок | Вид | Чому |
|---|---|---|
| `PressureDiary` → `Patient` | асоціація 1 — 1 | щоденник ведеться для одного пацієнта, пацієнт існує незалежно від щоденника |
| `PressureDiary` ◆— `Measurement` | композиція 1 — 0..* | виміри створює щоденник, вони існують лише в ньому |
| `PressureDiary` ⇢ `WeeklyAverage` | залежність | щоденник створює і повертає середнє, але не зберігає його |
| `PressureDiary` ⇢ винятки | залежність | методи щоденника кидають винятки |
| `InvalidMeasurementError`, `NoMeasurementsError` —▷ `DiaryError` | наслідування | спільний базовий виняток модуля |
