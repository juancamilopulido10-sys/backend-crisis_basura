from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from config import ADMIN_USER, ADMIN_PASSWORD
from database import get_db
from models import Admin
from schemas import LoginIn, TokenOut
from auth import verify_password, create_access_token, hash_password

router = APIRouter()


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.usuario == body.usuario).first()
    if admin is None or not verify_password(body.password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales invalidas")
    token = create_access_token({"sub": admin.usuario})
    return TokenOut(access_token=token)