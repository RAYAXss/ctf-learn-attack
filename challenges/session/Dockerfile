FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{t4mp3r_my_c00k13_4nd_b3c0m3_4dm1n}"
EXPOSE 5000
CMD ["python", "app.py"]
