from pydantic import BaseModel, Field, ConfigDict
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22014"])
    nama: str = Field(min_length=3, max_length=100)
    sks: int = Field(ge=1, le=6)

class MatkulOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    kode: str
    nama: str
    sks: int

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}

A = 5  # digit terakhir NIM 124140045

@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = None,
    batas: int = Query(default=5 + A, ge=1),
):
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]

@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

@app.post("/matkul", status_code=201, response_model=MatkulOut)
def tambah_matkul(data: MatkulIn):
    for m in DATA:
        if m["kode"] == data.kode:
            raise HTTPException(status_code=409, detail=f"Kode {data.kode} sudah ada")
    baru = data.model_dump()
    DATA.append(baru)
    return baru

@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, data: MatkulIn):
    for m in DATA:
        if m["kode"] == kode:
            m["nama"] = data.nama
            m["sks"] = data.sks
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    for i, m in enumerate(DATA):
        if m["kode"] == kode:
            DATA.pop(i)
            return
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)
# TODO 2: GET /matkul/{kode}, 404 bila tidak ada
# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
