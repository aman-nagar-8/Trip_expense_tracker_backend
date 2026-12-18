from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from mysql.connector import IntegrityError
from database.connection import get_db
from schemas.user_schema import UserCreate
from services.jwt_services import create_access_token, verify_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

router = APIRouter(prefix="/auth", tags=["Auth"])
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

@router.post("/login")
def login(data: LoginRequest, db=Depends(get_db)):
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, email, password FROM users WHERE email = %s", (data.email,))
        account = cursor.fetchone()
    finally:
        cursor.close()

    if not account or not verify_password(data.password, account["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({
        "sub": str(account["id"]),
        "email": account["email"],
        "name": account["name"],
    })
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": str(account["id"]), "name": account["name"], "email": account["email"]},
        "message": "Login successful",
    }

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db=Depends(get_db)):
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (data.name, data.email, hash_password(data.password)),
        )
        db.commit()
        user_id = cursor.lastrowid
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email is already registered")
    finally:
        cursor.close()

    token = create_access_token({"sub": str(user_id), "email": data.email, "name": data.name})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": str(user_id), "name": data.name, "email": data.email},
        "message": "User registered successfully",
    }

@router.get("/me")
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    payload = verify_access_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"user_id": payload.get("sub"), "email": payload.get("email"), "name": payload.get("name")}
