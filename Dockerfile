FROM python:3.10-slim

# Buat folder sesuai ketentuan
RUN mkdir -p /home/biomedis2526ga

# Jadikan sebagai working directory
WORKDIR /home/biomedis2526ga

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
