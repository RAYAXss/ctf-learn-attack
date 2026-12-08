FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{1d0r_1ds_4r3_n0t_s3cr3ts}"
EXPOSE 5000
CMD ["python", "app.py"]
