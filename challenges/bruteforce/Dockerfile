FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{n0_r4t3_l1m1t_n0_mercy}"
ENV ADMIN_PASSWORD="dolphin99"
EXPOSE 5000
CMD ["python", "app.py"]
