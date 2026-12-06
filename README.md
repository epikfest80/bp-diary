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

## Структура

```
bp_diary/
    __init__.py
    models.py     Patient, Measurement, WeeklyAverage, межі 140/90
    diary.py      PressureDiary і винятки
main.py           демонстрація трьох юз-кейсів
tests/            unit-тести pytest
docs/             діаграма класів (Mermaid і PNG)
Dockerfile        образ, що запускає main.py
.dockerignore     що не потрапляє в образ
.github/workflows/ci.yml   конвеєр CI
```

## Запуск

Потрібен Python 3.10 або новіший, сторонні бібліотеки не потрібні.

```
python3 main.py
```

`main.py` по черзі виконує три юз-кейси з поточним часом 07.12.2026 21:00. Він показує два
відхилені виміри (переплутані значення і вимір з майбутнього) і тиждень без вимірів:

```
Щоденник тиску: Іваненко Петро Миколайович

Юз-кейс 1. Додати вимір
  додано: 30.11.2026 08:00  128/82, пульс 72
  додано: 01.12.2026 20:00  135/88, пульс 75
  додано: 02.12.2026 08:00  152/94, пульс 80  ⚠ понад 140/90
  додано: 03.12.2026 21:00  140/90, пульс 77
  додано: 04.12.2026 08:00  131/84, пульс 70
  додано: 05.12.2026 20:00  146/89, пульс 79  ⚠ понад 140/90
  додано: 06.12.2026 08:00  138/92, пульс 74  ⚠ понад 140/90
  додано: 07.12.2026 08:00  126/80, пульс 68
  додано: 28.11.2026 08:00  165/101, пульс 85  ⚠ понад 140/90
  відхилено 85/120 (07.12 20:00): систолічний тиск 85 має бути більшим за діастолічний 120
  відхилено 130/85 (07.12 23:00): час виміру 2026-12-07 23:00 ще не настав

Юз-кейс 2. Середній тиск за тиждень
  30.11.2026 21:00 – 07.12.2026 21:00: 138.3/88.1 за 7 вимірами (у межах 140/90)
  тиждень до 15.01.2026: немає вимірів за період 2026-01-08 12:00 – 2026-01-15 12:00

Юз-кейс 3. Позначені виміри (понад 140/90)
   28.11.2026 08:00  165/101, пульс 85  ⚠ понад 140/90
   02.12.2026 08:00  152/94, пульс 80  ⚠ понад 140/90
   05.12.2026 20:00  146/89, пульс 79  ⚠ понад 140/90
   06.12.2026 08:00  138/92, пульс 74  ⚠ понад 140/90
```

## Тести

Тести на pytest лежать у теці `tests/` і викликають класи модуля напряму, без `main.py`.

```
pip install pytest
python3 -m pytest -v
```

Що перевіряють тести (`tests/test_diary.py`, 18 тестів з урахуванням параметризації):

| Тест | Що перевіряє |
|---|---|
| `test_add_measurement_stores_it`, `test_measurements_are_kept_in_time_order` | юз-кейс 1 |
| `test_weekly_average_uses_only_last_seven_days`, `test_weekly_average_above_limit_is_flagged` | юз-кейс 2 |
| `test_flagged_measurements_returns_only_above_limit` | юз-кейс 3 |
| `test_impossible_values_are_rejected`, `test_future_measurement_is_rejected` | порушення через `pytest.raises(InvalidMeasurementError)` |
| `test_weekly_average_without_measurements_raises` | `pytest.raises(NoMeasurementsError)` |
| `test_limit_140_90_boundary` | граничне значення правила: рівно 140/90 не позначається, 141/90 і 140/91 позначаються |
| `test_week_boundary_exactly_seven_days_is_included` | вимір рівно 7 діб тому входить у тиждень, на хвилину раніше — ні |
| `test_measurement_exactly_now_is_accepted` | вимір рівно в момент `now` приймається |

## Порядок роботи

1. `main`: діаграма класів і README.
2. `main`: код модуля і `main.py`.
3. Гілка `tests`: unit-тести; злиття в `main` через pull request.
4. Гілка `ci`: Dockerfile, `.dockerignore` і конвеєр CI; злиття в `main` через pull request
   з пройденим конвеєром (практикум 05).

## CI

Конвеєр GitHub Actions описано у файлі [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
Він запускається на кожен push у `main` і на кожен pull request у `main` і має дві стадії.

1. **test** — встановлює pytest і запускає `python -m pytest -v` на Python 3.11 і 3.13 (матриця
   з двох запусків).
2. **build** — виконується лише після успішної стадії test (`needs: test`). Вона:
   - збирає образ з `Dockerfile`;
   - один раз запускає його через `docker run`;
   - порівнює вивід образу з виводом `python main.py` на тому самому коміті (`diff`), щоб
     перевірити, що вони однакові;
   - перевіряє, що в `/app` в образі лежать лише `bp_diary` і `main.py`.

Якщо падає хоча б один тест, стадія build не запускається, і pull request позначається як
непройдений.

### Docker

Образ будується на `python:3.13-slim`, копіює код модуля і `main.py` у `/app` і запускає
`python main.py` від користувача без прав root. Тести, документація, README, налаштування
pytest і git у контекст збирання не потрапляють — їх відсікає `.dockerignore`.

Зібрати і запустити образ локально:

```
docker build -t bp-diary .
docker run --rm bp-diary
```

`docker run` друкує той самий вивід, що `python3 main.py`, наведений у розділі «Запуск».
