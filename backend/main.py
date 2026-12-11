from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid

app = FastAPI(title="LibSys API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Struktur data buku dari sisi pengguna
class Buku(BaseModel):
    judul: str
    penulis: str
    tahun: int

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

# Data buku sementara
daftar_buku = []
nomor_id = 1

# Data pengguna sementara
daftar_pengguna = []
nomor_user_id = 1

# Halaman utama backend
@app.get("/")
def beranda():
    return {"pesan": "Backend LibSys berhasil berjalan"}

@app.post("/api/register")
def register_akun(payload: RegisterRequest):
    global nomor_user_id
    email_bersih = payload.email.strip().lower()

    for user in daftar_pengguna:
        if user["email"] == email_bersih:
            raise HTTPException(status_code=400, detail="Email sudah terdaftar")

    user_baru = {
        "id": nomor_user_id,
        "name": payload.name.strip(),
        "email": email_bersih,
        "password": payload.password,
    }
    daftar_pengguna.append(user_baru)
    nomor_user_id += 1

    token = f"libsys-token-{uuid.uuid4().hex}"

    return {
        "pesan": "Registrasi berhasil",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_baru["id"],
            "name": user_baru["name"],
            "email": user_baru["email"],
        },
    }

@app.post("/api/login")
def login_akun(payload: LoginRequest):
    email_bersih = payload.email.strip().lower()

    for user in daftar_pengguna:
        if user["email"] == email_bersih and user["password"] == payload.password:
            token = f"libsys-token-{uuid.uuid4().hex}"
            return {
                "pesan": "Login berhasil",
                "access_token": token,
                "token_type": "bearer",
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                },
            }

    raise HTTPException(status_code=401, detail="Email atau password salah")

# 1. API untuk mengambil semua data buku (GET)
@app.get("/buku")
def ambil_semua_buku():
    return {"data": daftar_buku}

# 2. API untuk menambahkan data buku (POST)
@app.post("/buku")
def tambah_buku(buku: Buku):
    global nomor_id
    buku_baru = {"id": nomor_id, "judul": buku.judul, "penulis": buku.penulis, "tahun": buku.tahun}
    daftar_buku.append(buku_baru)
    nomor_id += 1
    return {"pesan": "Buku berhasil ditambahkan", "data": buku_baru}

# 3. API untuk mengedit data buku (PUT)
@app.put("/buku/{buku_id}")
def edit_buku(buku_id: int, buku_update: Buku):
    for buku in daftar_buku:
        if buku["id"] == buku_id:
            buku["judul"] = buku_update.judul
            buku["penulis"] = buku_update.penulis
            buku["tahun"] = buku_update.tahun
            return {"pesan": "Buku berhasil diedit", "data": buku}
    
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")

# 4. API untuk menghapus data buku (DELETE)
@app.delete("/buku/{buku_id}")
def hapus_buku(buku_id: int):
    for i, buku in enumerate(daftar_buku):
        if buku["id"] == buku_id:
            del daftar_buku[i]
            return {"pesan": "Buku berhasil dihapus"}
            
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")