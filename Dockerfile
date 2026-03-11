FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Crear carpeta data si no existe
RUN mkdir -p data

# Crear JSON vacío si no existe
RUN echo '{"warehouse":{"gridWidth":20,"gridHeight":15,"cellSize":1.0,"worldWidth":20.0,"worldHeight":15.0},"objects":[],"meta":{"exportedAt":"2024-01-01T00:00:00","totalObjects":0}}' > data/warehouse_layout.json

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]