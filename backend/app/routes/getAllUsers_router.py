from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth.token_auth import get_current_user
from db.db_connection import get_db_session as get_db
from models.user_model import User


router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me")
def get_me(db: Session = Depends(get_db), user_id: int = Depends(get_current_user)):
    """Renvoie le compte connecté"""
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    return {"id": user.id, "username": user.username}
