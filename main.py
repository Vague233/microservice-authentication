from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
from passlib.context import CryptContext
from fastapi.middleware.cors import CORSMiddleware #tambah ini

# app used
app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all source
    allow_credentials=True,
    allow_methods=["*"],  # allow all http method (GET, POST, etc)
    allow_headers=["*"],  # allow all type header
)

# hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# address
DB_URL = "postgresql://postgres:Imyselfwillmakemyparentsproud@host.docker.internal:5432/sistem_auth"

# try connect
try:
    conn = psycopg2.connect(DB_URL)
    print("Connected to PostgreSQL")
except Exception as e:
    print("Connection Failed, error:", e)

# pydantic conf
class registration(BaseModel):
    username: str
    password: str

# LOGIN
@app.post("/login")
def login(data: registration):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT kata_sandi FROM pengguna WHERE username = %s", (data.username,))
        hasil = cursor.fetchone()
        cursor.close()
        if not hasil:
            raise HTTPException(status_code=401, detail="username tidak ditemukan")
        
        password_database = hasil[0]

        password_true = pwd_context.verify(data.password, password_database)
        if not password_true:
            raise HTTPException(status_code=401, detail="kata sandi salah")
        
        return {"Massage" : f"Login berhasil, selamat datang {data.username}"}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"DEBUG LOG - Error Login: {e}")
        raise HTTPException(status_code=500, detail="Error from server")


# main
@app.get("/")
def welcome_massage():
    return {"Massage": "Welcome"}

# POST
@app.post("/register")
def user_list(data: registration):
    try:
        hashing = pwd_context.hash(data.password)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pengguna (username, kata_sandi) VALUES (%s, %s)",
            (data.username, hashing)
        )

        #save
        conn.commit()
        cursor.close()

        return {"Massage": f"Akun {data.username} telah dibuat"}

    # when failed   
    except Exception as e:
        conn.rollback()
        print(f"DEBUG LOG - Error dari Database: {e}")
        raise HTTPException(status_code=400, detail="gagal daftar, mungkin username sudah terpakai atau hal lainnya")