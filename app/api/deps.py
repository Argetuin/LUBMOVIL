from fastapi import Request, HTTPException, status
from app.models.models import RoleEnum

async def get_current_user(request: Request):
    """
    Recupera el usuario inyectado por el middleware.
    """
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado",
        )
    return user

async def get_admin_user(request: Request):
    """
    Verifica si el usuario actual tiene el rol de administrador.
    """
    user = await get_current_user(request)
    if user.get("role") != RoleEnum.admin.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: Se requieren permisos de administrador",
        )
    return user
