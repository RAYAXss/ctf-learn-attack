FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{ssrf_f4c1l3_l0c4lh0st_4dm1n_p4n3l}"
EXPOSE 5000
CMD ["python", "app.py"]
