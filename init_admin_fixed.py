from app.core import security
import sqlite3
from pathlib import Path

def setup_admin():
    db_path = Path("database.db").resolve()
    print(f"Usando base de datos en: {db_path}")
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # Asegurarse de que la tabla exista (por si acaso create_all no ha corrido)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR NOT NULL UNIQUE,
        hashed_password VARCHAR NOT NULL,
        role VARCHAR NOT NULL,
        is_active BOOLEAN NOT NULL
    )
    """)
    
    hashed = security.get_password_hash("admin123")
    try:
        cursor.execute(
            "INSERT OR REPLACE INTO users (username, hashed_password, role, is_active) VALUES (?, ?, ?, ?)",
            ("admin", hashed, "admin", 1)
        )
        conn.commit()
        print("Usuario administrador creado con éxito: admin / admin123")
    except Exception as e:
        print(f"Error al crear usuario: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    setup_admin()
