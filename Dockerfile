FROM python:3.12-slim

WORKDIR /app

# Зависимости отдельным слоем — быстрее пересборка
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# База данных пишется в /app/barbershop.db — монтируйте volume, чтобы записи не терялись
ENV PYTHONUNBUFFERED=1

CMD ["python", "bot.py"]
