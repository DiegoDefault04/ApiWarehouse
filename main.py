from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json, os
from datetime import datetime

app = FastAPI(title="Warehouse AR API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_PATH = "data/warehouse_layout.json"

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

class WarehouseConfig(BaseModel):
    warehouse: WarehouseMeta
    objects: List[WarehouseObject]
    meta: Optional[dict] = None

# ── Endpoints ────────────────────────────────────────
@app.get("/warehouse", response_model=WarehouseConfig)
def get_warehouse():
    """Retorna el layout actual del almacén"""
    if not os.path.exists(DATA_PATH):
        raise HTTPException(404, "Layout no encontrado")
    with open(DATA_PATH) as f:
        return json.load(f)

@app.get("/warehouse/version")
def get_version():
    """Retorna solo la fecha de modificación para saber si hay cambios"""
    if not os.path.exists(DATA_PATH):
        raise HTTPException(404, "Layout no encontrado")
    ts = os.path.getmtime(DATA_PATH)
    return {
        "lastModified": datetime.fromtimestamp(ts).isoformat(),
        "timestamp": ts
    }

@app.put("/warehouse")
def update_warehouse(config: WarehouseConfig):
    """Actualiza el layout (llamado desde el editor web)"""
    with open(DATA_PATH, "w") as f:
        json.dump(config.dict(), f, indent=2)
    return {"status": "ok", "updatedAt": datetime.now().isoformat()}
