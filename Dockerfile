FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
# requirements.txt está en UTF-16; en la imagen se usa solo psycopg2-binary (no requiere compilar)
RUN python -c "t=open('requirements.txt','rb').read().decode('utf-16'); open('req.txt','w').write('\n'.join(l for l in t.splitlines() if not l.startswith('psycopg2==')))" \
    && pip install --no-cache-dir -r req.txt
COPY . .
RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8000
CMD ["sh", "-c", "python docker/inicializar.py && exec gunicorn app:app --bind 0.0.0.0:8000 --workers 2"]
