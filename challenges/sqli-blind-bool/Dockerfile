FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{bo0l34n_or4cl3_on3_b1t_4t_4_t1m3}"
EXPOSE 5000
CMD ["python", "app.py"]
