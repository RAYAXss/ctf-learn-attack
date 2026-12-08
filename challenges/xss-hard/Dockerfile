FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{csp_un54f3_1nl1n3_bl4ckl1st_byp4ss3d}"
EXPOSE 5000
CMD ["python", "app.py"]
