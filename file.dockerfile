# استخدام نسخة بايثون الرسمية والخفيفة
FROM python:3.10-slim

# تثبيت أداة FFmpeg وتحديث حزم النظام داخل السيرفر
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# تحديد مجلد العمل داخل السيرفر
WORKDIR /app

# نسخ ملف المتطلبات وتثبيته
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# نسخ باقي ملفات البوت
COPY . .

# الأمر المسؤول عن تشغيل البوت
CMD ["python", "bot.py"]
