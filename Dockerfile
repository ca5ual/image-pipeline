# Builder stage
FROM python:3.12-slim AS builder

# dependencies needed to build Python packages
RUN apt-get update && apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# better for caching
COPY requirements.txt .

RUN python -m pip install --upgrade pip
RUN pip install --prefix=/install -r requirements.txt

COPY . . 

# Final stage
FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /install /usr/local

COPY --from=builder /app /app

ENTRYPOINT ["python3"]
CMD ["processor.py"]