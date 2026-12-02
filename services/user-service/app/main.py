from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

app = FastAPI(title="User & Auth Service", version="1.0.0")


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


@app.get("/health")
async def health():
    return {"service": "user-service", "status": "healthy"}


@app.post("/register", status_code=201)
async def register_user(payload: UserRegister):
    # Production: hash password with Argon2/bcrypt, persist to PostgreSQL
    return {"message": "User registered", "email": payload.email}


@app.post("/login")
async def login_user(payload: UserLogin):
    # Production: verify password hash, issue RS256 JWT access & refresh tokens
    if not payload.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": "jwt-placeholder-token", "token_type": "bearer"}


@app.get("/profile/{user_id}")
async def get_profile(user_id: str):
    return {"user_id": user_id, "role": "customer"}
