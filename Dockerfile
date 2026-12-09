FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONIOENCODING=utf-8 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# ติดตั้ง dependency ก่อน copy โค้ด เพื่อให้ Docker ใช้ layer cache ได้เมื่อแก้แค่โค้ด
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# รันด้วย user ทั่วไปแทน root
RUN useradd --create-home cosmic
USER cosmic

ENTRYPOINT ["python", "main.py"]
CMD ["help"]
