FROM python:3.12-slim

# 1. Install OS-level dependencies for Pillow
RUN apt-get update && apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . .

RUN python -m pip install --upgrade pip
RUN pip install -r requirements.txt

RUN mkdir -p images/input images/output images/processed

ENTRYPOINT ["python3"]
CMD ["processor.py"]