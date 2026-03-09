from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path

# Imports de Base de Datos y Seguridad
from app.database.session import engine, get_db
from app.models import models
from app.api.routes import routes, auth
from app.core import security
from sqlalchemy.orm import Session
from sqlalchemy import func

# Crear las tablas en database.db automáticamente
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="LubMovil ERP", description="Sistema Integral LubMovil para operaciones de campo.")

# --- MIDDLEWARE DE AUTENTICACION PARA WEB ---
# Verificamos la cookie en cada petición para proteger el acceso
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    # Rutas públicas (Login, estáticos, API de login)
    public_paths = ["/login", "/static", "/api/v1/login", "/api/v1/dolar-rates"]
    
    if any(request.url.path.startswith(p) for p in public_paths):
        return await call_next(request)
    
    # Verificar token en la cookie
    token = request.cookies.get("access_token")
    if not token or not token.startswith("Bearer "):
        return RedirectResponse(url="/login")
    
    try:
        # Extraer token y decodificar
        jwt_token = token.split(" ")[1]
        payload = security.decode_access_token(jwt_token)
        if not payload:
            return RedirectResponse(url="/login")
        
        # Inyectar información del usuario en el estado de la petición
        request.state.user = payload
    except Exception:
        return RedirectResponse(url="/login")

    return await call_next(request)

# Incluir Rutas
app.include_router(auth.router, prefix="/api/v1", tags=["Autenticación"])
app.include_router(routes.router, prefix="/api/v1", tags=["Inventario - Paso 3"])

# Directorios absolutos
BASE_DIR = Path(__file__).resolve().parent

# Montar archivos estáticos
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/", response_class=HTMLResponse)
async def read_dashboard(request: Request, db: Session = Depends(get_db)):
    user = getattr(request.state, "user", None)
    stats = None
    
    if user and user.get("role") == "admin":
        # Calcular estadísticas para el Admin
        total_products = db.query(models.Product).count()
        total_stock_value = db.query(func.sum(models.Product.stock_units * models.Product.unit_cost_usd)).scalar() or 0
        critical_stock_count = db.query(models.Product).filter(models.Product.stock_units <= models.Product.min_stock_alert).count()
        
        stats = {
            "total_products": total_products,
            "total_stock_value": round(total_stock_value, 2),
            "critical_stock_count": critical_stock_count
        }

    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "Dashboard Principal | LubMovil",
        "user": user,
        "stats": stats
    })

@app.get("/inventory", response_class=HTMLResponse)
async def read_inventory(request: Request):
    return templates.TemplateResponse("inventory.html", {
        "request": request,
        "title": "Inventario | LubMovil",
        "user": getattr(request.state, "user", None)
    })
