FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{uN10n_b4s3d_sql1_1s_f34rs0m3}"
EXPOSE 5000
CMD ["python", "app.py"]
