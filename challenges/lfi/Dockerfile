FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY pages ./pages
ARG FLAG="CTF{p4th_tr4v3rs4l_t0_th3_s3cr3t}"
RUN mkdir -p /app/secret && echo "$FLAG" > /app/secret/flag.txt
EXPOSE 5000
CMD ["python", "app.py"]
