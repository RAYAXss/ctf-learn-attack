FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{xss_c00k13_st34l1ng_w0rks}"
EXPOSE 5000
CMD ["python", "app.py"]
