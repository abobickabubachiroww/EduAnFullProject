
FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV MODEL_PATH=/app/model/model_v3.joblib
ENV STUDENT_DB_PATH=/app/storage/students.sqlite3
ENV STUDENT_SEED_PATH=/app/data/student_dropout_dataset_v3.csv

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python train.py --artifacts /app/model --reports /app/reports

RUN mkdir -p /app/storage

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]