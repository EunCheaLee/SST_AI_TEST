FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/function

WORKDIR /function

# 시스템 패키지 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    g++ \
    default-jdk \
    wget \
    curl \
    libpq-dev \
    libopenblas-dev \
    liblapack-dev \
    libffi-dev \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# pip 업그레이드
RUN pip install --upgrade pip setuptools wheel

RUN pip install --no-cache-dir numpy==1.26.4 pandas==2.2.2

# PyTorch CPU wheel 먼저 설치
RUN pip install --no-cache-dir torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir numpy==1.26.4 pandas==2.2.2

# requirements 설치 (torch는 이미 설치했으므로 requirements.txt에서 제거)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN rm -rf ~/.cache/pip

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
