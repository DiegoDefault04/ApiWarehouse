from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import json, os, base64, shutil
from datetime import datetime

app = FastAPI(title="Warehouse AR API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_PATH   = "data/warehouse_layout.json"
IMAGES_PATH = "data/images"

os.makedirs(IMAGES_PATH, exist_ok=True)

# ── Modelos ──────────────────────────────────────────
class WarehouseMeta(BaseModel):
    gridWidth: int
    gridHeight: int
    cellSize: float
    worldWidth: float
    worldHeight: float

class WarehouseObject(BaseModel):
    type: str
    gridX: int
    gridZ: int
    worldX: float
    worldZ: float
    rotation: float

class EntryPoint(BaseModel):
    id: str
    name: str
    gridX: int
    gridZ: int
    worldX: float
    worldZ: float
    rotation: float
    colorIdx: Optional[int] = 0
    imageBase64: Optional[str] = None  # imagen en base64

class WarehouseConfig(BaseModel):
    warehouse: WarehouseMeta
    objects: List[WarehouseObject]
    entries: Optional[List[EntryPoint]] = []
    meta: Optional[dict] = None

# ── Endpoints layout ─────────────────────────────────
@app.get("/warehouse", response_model=WarehouseConfig)
def get_warehouse():
    if not os.path.exists(DATA_PATH):
        raise HTTPException(404, "Layout no encontrado")
    with open(DATA_PATH) as f:
        return json.load(f)

@app.get("/warehouse/version")
def get_version():
    if not os.path.exists(DATA_PATH):
        raise HTTPException(404, "Layout no encontrado")
    ts = os.path.getmtime(DATA_PATH)
    return {
        "lastModified": datetime.fromtimestamp(ts).isoformat(),
        "timestamp": ts
    }

@app.put("/warehouse")
def update_warehouse(config: WarehouseConfig):
    # Guardar imágenes de entradas en disco
    if config.entries:
        for entry in config.entries:
            if entry.imageBase64:
                img_path = os.path.join(IMAGES_PATH, f"{entry.id}.png")
                img_data = entry.imageBase64
                # Quitar prefijo data:image/png;base64,
                if "," in img_data:
                    img_data = img_data.split(",")[1]
                with open(img_path, "wb") as f:
                    f.write(base64.b64decode(img_data))
                # No guardar base64 en el JSON (muy pesado)
                entry.imageBase64 = None

    with open(DATA_PATH, "w") as f:
        json.dump(config.dict(), f, indent=2)

    return {"status": "ok", "updatedAt": datetime.now().isoformat()}

# ── Endpoint para descargar imagen de entrada ────────
@app.get("/warehouse/image/{entry_id}")
def get_entry_image(entry_id: str):
    img_path = os.path.join(IMAGES_PATH, f"{entry_id}.png")
    if not os.path.exists(img_path):
        raise HTTPException(404, f"Imagen '{entry_id}' no encontrada")
    return FileResponse(img_path, media_type="image/png")

# ── Endpoint para listar imágenes disponibles ────────
@app.get("/warehouse/images")
def list_images():
    if not os.path.exists(IMAGES_PATH):
        return {"images": []}
    files = [f.replace(".png","") for f in os.listdir(IMAGES_PATH) if f.endswith(".png")]
    return {"images": files}