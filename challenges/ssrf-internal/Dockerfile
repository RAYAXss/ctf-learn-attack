FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{ssrf_p1v0t_1nt0_th3_1nt3rn4l_n3tw0rk}"
EXPOSE 5000
CMD ["python", "app.py"]
