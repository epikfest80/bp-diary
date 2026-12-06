# Образ, що запускає демонстрацію трьох юз-кейсів модуля «Щоденник тиску».
FROM python:3.13-slim

# без .pyc-файлів і з небуферизованим виводом, щоб docker run друкував усе одразу
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# у контекст збирання потрапляють лише bp_diary/ і main.py, решту відсікає .dockerignore
COPY . .

# запуск не від root
RUN useradd --create-home --uid 10001 app
USER app

CMD ["python", "main.py"]
