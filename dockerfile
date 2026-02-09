# Imagem base Python
FROM python:3.12-slim

# Evitar buffers em logs
ENV PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_NO_CACHE_DIR=off

# Dependências de sistema (úteis para PDF, OCR, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    poppler-utils \
    tesseract-ocr \
    libglib2.0-0 \
    libgl1 \
  && rm -rf /var/lib/apt/lists/*

# Diretório de trabalho dentro do container
WORKDIR /app

# Copia configs de build primeiro (melhor cache)
COPY pyproject.toml ./

# Copia o código fonte
COPY src ./src

# Se tiver outros arquivos importantes pro runtime, descomenta:
# COPY plan.json ./plan.json
# COPY prompts ./prompts
# COPY json_extractor_output ./json_extractor_output

# Instala o pacote (equivalente a `pip install .`)
RUN pip install .

# Diretório de dados ( PDFs / arquivos de trabalho )
RUN mkdir -p /app/data

# Ponto de entrada: roda o CLI da tua pipeline
ENTRYPOINT ["dataapp-cli"]