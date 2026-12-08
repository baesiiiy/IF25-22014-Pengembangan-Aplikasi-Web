from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Matkul

Base.metadata.create_all(bind=engine)


class MatkulCreate(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3, max_length=100)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(default=None, ge=1, le=6),
    batas: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(Matkul)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    stmt = stmt.limit(batas)
    return db.scalars(stmt).all()


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(data: MatkulCreate, db: Session = Depends(get_db)):
    sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == data.kode))
    if sudah_ada:
        raise HTTPException(status_code=409, detail=f"Kode {data.kode} sudah ada")

    baru = Matkul(kode=data.kode, nama=data.nama, sks=data.sks)
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return baru

# TODO: GET /matkul dan POST /matkul memakai basis data (409 bila kode sudah ada)
