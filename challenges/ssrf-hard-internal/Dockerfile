FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{bl4ckl1st_f0rg0t_th3_l3g4cy_4l14s}"
EXPOSE 5000
CMD ["python", "app.py"]
