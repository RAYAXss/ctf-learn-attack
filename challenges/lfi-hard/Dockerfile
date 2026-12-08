FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY archives ./archives
ARG FLAG="CTF{d0ubl3_dot_sl4sh_byp4ss3s_s1ngl3_p4ss_f1lt3r}"
RUN echo "$FLAG" > /flag.txt
EXPOSE 5000
CMD ["python", "app.py"]
