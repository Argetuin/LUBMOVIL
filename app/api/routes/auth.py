from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import timedelta

from app.database.session import get_db
from app.models.models import User
from app.core import security
from app.schemas import schemas

router = APIRouter()

@router.post("/login")
def login(
    response: Response, 
    username: str = Form(...), 
    password: str = Form(...), 
    db: Session = Depends(get_db)
):
    """
    Ruta para autenticar usuarios y establecer una Cookie con el JWT.
    """
    user = db.query(User).filter(User.username == username).first()
    
    if not user or not security.verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Crear Token
    access_token = security.create_access_token(
        data={"sub": user.username, "role": user.role.value}
    )
    
    # Guardar en Cookie (más seguro para web que LocalStorage)
    response.set_cookie(
        key="access_token", 
        value=f"Bearer {access_token}", 
        httponly=True, 
        max_age=60*60*24, # 1 día
        samesite="lax"
    )
    
    return {"message": "Login exitoso", "role": user.role.value}

@router.get("/logout")
def logout(response: Response):
    """Limpia la cookie de sesión."""
    response.delete_cookie("access_token")
    return RedirectResponse(url="/login")
