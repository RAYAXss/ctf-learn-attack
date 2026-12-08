FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY import_challenges.py .
COPY challenges.json .
CMD ["python", "import_challenges.py"]
