FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY bibliotheque ./bibliotheque
ARG FLAG="CTF{0s_p4th_j01n_4bs0lut3_p4th_1gn0r3s_b4s3}"
RUN echo "$FLAG" > /flag.txt
EXPOSE 5000
CMD ["python", "app.py"]
