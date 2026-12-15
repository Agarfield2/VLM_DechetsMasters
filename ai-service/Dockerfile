FROM python:3.12-slim
WORKDIR /app
ARG WITH_MODEL=0
COPY requirements.txt requirements-model.txt ./
# Image legere par defaut (mock). WITH_MODEL=1 ajoute torch (version CPU) et transformers pour GroundingDINO,
# plusieurs Go : voir docker-compose.model.yml et README_MODELE.md.
RUN if [ "$WITH_MODEL" = "1" ]; then \
      pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements-model.txt; \
    else \
      pip install --no-cache-dir -r requirements.txt; \
    fi
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
