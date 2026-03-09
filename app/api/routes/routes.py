from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas import schemas
from app.crud import crud
from app.core import bcv
from app.api.deps import get_admin_user

router = APIRouter()

from app.models.models import Setting

@router.get("/dolar-rates", summary="Consultar Tasas del Dólar (Oficial y Paralelo)")
def get_current_dolar_rates(db: Session = Depends(get_db)):
    """
    Obtiene las tasas de cambio (Oficial, Paralelo, Euro) usando DolarAPI, 
    y calcula el % de variación comparando con el registro anterior guardado en DB.
    """
    rate_info = bcv.get_dolar_rates()
    if not rate_info:
        raise HTTPException(status_code=503, detail="No se pudo obtener las tasas del dólar. El servicio no está disponible.")

    # Variables de persistencia en BD
    keys_map = {
        "oficial": "tasa_oficial_last",
        "paralelo": "tasa_paralelo_last",
        "euro": "tasa_euro_last"
    }

    for moneda, data in rate_info.items():
        if data is None or "tasa" not in data:
            continue
            
        current_rate = float(data["tasa"])
        db_key = keys_map.get(moneda)
        
        # Buscar tasa anterior
        setting_record = db.query(Setting).filter(Setting.key == db_key).first()
        
        # Inicializar default si no existe
        previous_rate = current_rate
        if setting_record:
            previous_rate = float(setting_record.value)
        else:
            # Crear si no existe por primera vez
            setting_record = Setting(key=db_key, value=str(current_rate))
            db.add(setting_record)
            db.commit()
            
        # Calcular variacion
        diff = current_rate - previous_rate
        pct_change = 0.0
        direction = "stable"
        
        if previous_rate > 0:
            pct_change = (diff / previous_rate) * 100

        if diff > 0.001:
            direction = "up"
        elif diff < -0.001:
            direction = "down"

        # Inyectar al JSON de respuesta
        rate_info[moneda]["variacion_pct"] = pct_change
        rate_info[moneda]["variacion_abs"] = diff
        rate_info[moneda]["direccion"] = direction
        rate_info[moneda]["tasa_anterior"] = previous_rate

        # Actualizar base de datos con la nueva tasa (solo si cambió para no sobrecargar el DB)
        if direction != "stable":
            setting_record.value = str(current_rate)
            db.commit()

    return rate_info

@router.post("/products/", response_model=schemas.ProductResponse, summary="Cargar Aceite (Producto)", dependencies=[Depends(get_admin_user)])
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """
    Registra un bulto de aceite y automatiza el cálculo del costo unitario ($).
    """
    if product.units_per_box not in [6, 12]:
        raise HTTPException(status_code=400, detail="Units per box must be 6 or 12")
    return crud.create_product(db=db, product=product)

@router.get("/products/", response_model=List[schemas.ProductResponse], summary="Ver Stock de Aceites")
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Consulta todo el inventario de aceites y sus costos unitarios calculados automáticamente.
    """
    products = crud.get_products(db, skip=skip, limit=limit)
    return products

@router.put("/products/{product_id}", response_model=schemas.ProductResponse, summary="Editar Producto", dependencies=[Depends(get_admin_user)])
def update_product(product_id: int, product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """
    Actualiza la información de un producto y recalcula su costo unitario.
    """
    db_product = crud.update_product(db, product_id, product)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@router.delete("/products/{product_id}", summary="Eliminar Producto", dependencies=[Depends(get_admin_user)])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Elimina un producto del inventario de forma permanente.
    """
    success = crud.delete_product(db, product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

@router.post("/products/{product_id}/add-stock", response_model=schemas.ProductResponse, summary="Cargar Bulto (Aumentar Stock)", dependencies=[Depends(get_admin_user)])
def add_product_stock(product_id: int, stock_data: schemas.ProductAddStock, db: Session = Depends(get_db)):
    """
    Registra la carga de una nueva caja para un producto existente, 
    incrementando el stock y actualizando el costo unitario.
    """
    db_product = crud.add_stock(db, product_id, stock_data.units_to_add, stock_data.new_box_price_usd)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product
