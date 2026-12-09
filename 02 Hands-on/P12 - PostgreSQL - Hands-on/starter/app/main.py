from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Matkul

app = FastAPI(title="API Mata Kuliah - PostgreSQL & SQLAlchemy")

DB = Annotated[Session, Depends(get_db)]


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=3, max_length=12)
    nama: str = Field(..., min_length=1)
    sks: int = Field(..., ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(MatkulIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


@app.get("/matkul", response_model=list[MatkulOut])
def daftar(db: DB, sks: int | None = None, batas: int = 12):
    stmt = select(Matkul).order_by(Matkul.id)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    return db.scalars(stmt.limit(batas)).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail(kode: str, db: DB):
    item = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if item is None:
        raise HTTPException(404, "Mata kuliah tidak ditemukan")
    return item


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah(m: MatkulIn, db: DB):
    if db.scalar(select(Matkul).where(Matkul.kode == m.kode)) is not None:
        raise HTTPException(409, "Kode sudah ada")
    baru = Matkul(**m.model_dump())
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah(kode: str, m: MatkulIn, db: DB):
    item = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if item is None:
        raise HTTPException(404, "Mata kuliah tidak ditemukan")
    if m.kode != kode and db.scalar(select(Matkul).where(Matkul.kode == m.kode)) is not None:
        raise HTTPException(409, "Kode sudah ada")
    for k, v in m.model_dump().items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/matkul/{kode}", status_code=204)
def hapus(kode: str, db: DB):
    item = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if item is None:
        raise HTTPException(404, "Mata kuliah tidak ditemukan")
    db.delete(item)
    db.commit()
