FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY txcat ./txcat
COPY data ./data
CMD ["python", "-m", "txcat.cli", "data/transactions.csv", "--db", "/tmp/tx.db"]
