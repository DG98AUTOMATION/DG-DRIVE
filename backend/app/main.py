import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt
import psycopg
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from pwdlib import PasswordHash

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://dgdrive:dgdrive@localhost:5432/dgdrive")
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "720"))
password_hash = PasswordHash.recommended()
bearer = HTTPBearer(auto_error=False)


def db():
    return psycopg.connect(DATABASE_URL)


def initialize_database():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'member' CHECK (role IN ('admin','member')),
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)
        email = os.getenv("ADMIN_EMAIL", "").strip().lower()
        password = os.getenv("ADMIN_PASSWORD", "")
        if email and password:
            conn.execute(
                """INSERT INTO users (email, display_name, password_hash, role)
                   VALUES (%s, %s, %s, 'admin')
                   ON CONFLICT (email) DO NOTHING""",
                (email, os.getenv("ADMIN_DISPLAY_NAME", "DG Administrator"), password_hash.hash(password)),
            )


@asynccontextmanager
async def lifespan(_: FastAPI):
    if not JWT_SECRET or len(JWT_SECRET) < 32:
        raise RuntimeError("JWT_SECRET must be set to a random value of at least 32 characters")
    initialize_database()
    yield


app = FastAPI(
    title="DG DRIVE API",
    version="0.2.0",
    description="Private self-hosted cloud storage API",
    lifespan=lifespan,
)

origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:8080").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


class LoginInput(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class UserCreate(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    display_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=12, max_length=256)
    role: Literal["admin", "member"] = "member"


class UserUpdate(BaseModel):
    role: Literal["admin", "member"] | None = None
    is_active: bool | None = None


def issue_token(user):
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user["id"]), "iat": now, "exp": now + timedelta(minutes=TOKEN_MINUTES)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập")
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Phiên đăng nhập không hợp lệ hoặc đã hết hạn")
    with db() as conn:
        user = conn.execute(
            "SELECT id, email, display_name, role, is_active, created_at FROM users WHERE id=%s",
            (user_id,),
        ).fetchone()
    if not user or not user[4]:
        raise HTTPException(status_code=401, detail="Tài khoản không tồn tại hoặc đã bị khóa")
    return {"id": user[0], "email": user[1], "display_name": user[2], "role": user[3], "is_active": user[4], "created_at": user[5]}


def admin_user(user=Depends(current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Chỉ quản trị viên mới được thực hiện thao tác này")
    return user


@app.get("/health", tags=["system"])
def health():
    try:
        with db() as conn:
            conn.execute("SELECT 1")
        return {"service": "dg-drive-api", "status": "ok", "database": "ok", "version": "0.2.0"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.get("/api/v1")
def api_root():
    return {"name": "DG DRIVE", "api_version": "v1", "phase": 2, "message": "Authentication and user administration enabled"}


@app.post("/api/v1/auth/login")
def login(data: LoginInput):
    email = data.email.strip().lower()
    with db() as conn:
        row = conn.execute(
            "SELECT id, email, display_name, password_hash, role, is_active FROM users WHERE email=%s",
            (email,),
        ).fetchone()
    if not row or not row[5] or not password_hash.verify(data.password, row[3]):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")
    user = {"id": row[0], "email": row[1], "display_name": row[2], "role": row[4], "is_active": row[5]}
    return {"access_token": issue_token(user), "token_type": "bearer", "expires_in": TOKEN_MINUTES * 60, "user": user}


@app.get("/api/v1/auth/me")
def me(user=Depends(current_user)):
    return user


@app.post("/api/v1/admin/users", status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, _: dict = Depends(admin_user)):
    email = data.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=422, detail="Email không hợp lệ")
    try:
        with db() as conn:
            row = conn.execute(
                """INSERT INTO users (email, display_name, password_hash, role)
                   VALUES (%s, %s, %s, %s)
                   RETURNING id, email, display_name, role, is_active, created_at""",
                (email, data.display_name.strip(), password_hash.hash(data.password), data.role),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Email đã tồn tại")
    return {"id": row[0], "email": row[1], "display_name": row[2], "role": row[3], "is_active": row[4], "created_at": row[5]}


@app.get("/api/v1/admin/users")
def list_users(_: dict = Depends(admin_user)):
    with db() as conn:
        rows = conn.execute(
            "SELECT id, email, display_name, role, is_active, created_at FROM users ORDER BY id"
        ).fetchall()
    return [{"id": r[0], "email": r[1], "display_name": r[2], "role": r[3], "is_active": r[4], "created_at": r[5]} for r in rows]


@app.patch("/api/v1/admin/users/{user_id}")
def update_user(user_id: int, data: UserUpdate, actor=Depends(admin_user)):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Không có thay đổi")
    if user_id == actor["id"] and changes.get("is_active") is False:
        raise HTTPException(status_code=400, detail="Không thể tự khóa tài khoản đang đăng nhập")
    fields = []
    values = []
    for key, value in changes.items():
        fields.append(f"{key} = %s")
        values.append(value)
    values.append(user_id)
    with db() as conn:
        row = conn.execute(
            f"UPDATE users SET {', '.join(fields)} WHERE id=%s RETURNING id, email, display_name, role, is_active, created_at",
            values,
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")
    return {"id": row[0], "email": row[1], "display_name": row[2], "role": row[3], "is_active": row[4], "created_at": row[5]}
