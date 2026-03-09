from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pathlib import Path
import os

# Determinar la ruta base del proyecto (C:/Users/argen/Documents/LUB-MOVIL)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Archivo SQLite para desarrollo local
SQLALCHEMY_DATABASE_URL = f"sqlite:///{BASE_DIR}/database.db"

# Crear el motor de SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependencia de FastAPI para inyectar la sesión de la base de datos en las rutas.
    Asegura que la conexión se cierre al finalizar cada petición.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
