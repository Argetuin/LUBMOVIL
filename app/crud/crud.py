from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas

def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Product).offset(skip).limit(limit).all()

def create_product(db: Session, product: schemas.ProductCreate):
    # Lógica de Producción (Módulo 1): Calculadora de Costo Real
    calculated_unit_cost = product.box_price_usd / product.units_per_box
    
    # Asumimos que al registrar un "bulto", sumamos stock_units.
    # Por ahora solo definimos el producto. En una app real de inventario crearías
    # un endpoint separado para "Cargar Stock". Pero la instrucción pide:
    # "Que al meter una caja de $45 de 12 unidades, el sistema te diga que cada litro cuesta $3.75".
    
    db_product = models.Product(
        name=product.name,
        description=product.description,
        units_per_box=product.units_per_box,
        box_price_usd=product.box_price_usd,
        unit_cost_usd=calculated_unit_cost,
        stock_units=product.units_per_box # Inicialmente le metemos el primer bulto
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product_update: schemas.ProductCreate):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        return None
        
    db_product.name = product_update.name
    db_product.description = product_update.description
    db_product.units_per_box = product_update.units_per_box
    db_product.box_price_usd = product_update.box_price_usd
    db_product.unit_cost_usd = product_update.box_price_usd / product_update.units_per_box
    # Nota: No tocamos stock_units aquí para no alterar el inventario físico por error en edición de datos base
    
    db.commit()
    db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        return False
    db.delete(db_product)
    db.commit()
    return True

def add_stock(db: Session, product_id: int, units: int, box_price: float):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        return None
    
    # Sumar al stock actual
    db_product.stock_units += units
    
    # Actualizar el precio de referencia al del último bulto cargado
    db_product.box_price_usd = box_price
    db_product.unit_cost_usd = box_price / db_product.units_per_box
    
    db.commit()
    db.refresh(db_product)
    return db_product
