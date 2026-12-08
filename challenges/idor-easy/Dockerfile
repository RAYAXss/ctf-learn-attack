FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{1d0r_f4c1l3_n0_4uth_4t_4ll}"
EXPOSE 5000
CMD ["python", "app.py"]
