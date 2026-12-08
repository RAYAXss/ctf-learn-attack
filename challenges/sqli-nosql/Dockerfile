FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{n0sql_0p3r4t0r_1nj3ct10n_byp4ss3d_4uth}"
ENV ADMIN_PASSWORD="Tr0ub4dor&3xtra2026"
EXPOSE 5000
CMD ["python", "app.py"]
