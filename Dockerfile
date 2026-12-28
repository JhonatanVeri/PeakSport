FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
# En la imagen se usa solo psycopg2-binary (no requiere compilar)
RUN grep -v '^psycopg2==' requirements.txt > req.txt \
    && pip install --no-cache-dir -r req.txt
COPY . .
RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8000
CMD ["sh", "-c", "python docker/inicializar.py && exec gunicorn app:app --bind 0.0.0.0:8000 --workers 2"]
