from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from database import engine, get_db
from models import Base
import services


app = FastAPI()

Base.metadata.create_all(bind=engine)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@app.get("/")
def home():
    return {
        "message": "Auth API đang hoạt động"
    }


@app.post("/auth/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    user = services.register_user(
        data.email,
        data.password,
        db
    )

    return {
        "message": "Đăng ký thành công",
        "data": {
            "id": user.id,
            "email": user.email
        }
    }


@app.post("/auth/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    token = services.login_user(
        data.email,
        data.password,
        db
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@app.get("/users/me")
def get_me(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user = services.get_current_user(
        token,
        db
    )

    return {
        "id": user.id,
        "email": user.email
    }