from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from .utils import (
    hash_password,
    verify_password,
    create_access_token,
    load_users,
    save_users,
)

router = APIRouter()


# ✅ Use Email Instead of Username
class UserSignup(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# 🔹 REGISTER
@router.post("/register")
def register(user: UserSignup):
    users = load_users()

    if user.email in users:
        raise HTTPException(status_code=400, detail="Email already registered")

    users[user.email] = {
        "password": hash_password(user.password)
    }

    save_users(users)
    return {"message": "User registered successfully"}


# 🔹 LOGIN
@router.post("/login")
def login(user: UserLogin):
    users = load_users()

    if user.email not in users:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    if not verify_password(user.password, users[user.email]["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    access_token = create_access_token({"sub": user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }