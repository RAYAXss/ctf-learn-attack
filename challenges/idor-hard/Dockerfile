FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ENV FLAG="CTF{b0l4_g3t_r0ut3_f0rg0t_th3_0wn3rsh1p_ch3ck}"
ENV JWT_SECRET="chancellerie-royaume-polygone-secret-dev-only-32o"
EXPOSE 5000
CMD ["python", "app.py"]
