import sqlite3
from app.core import security
from app.models.models import RoleEnum
from pathlib import Path
import os

# Ruta absoluta a la base de datos
db_path = Path("database.db").resolve()

def create_admin_user(username, password):
    hashed = security.get_password_hash(password)
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    try:
        # Verificar si ya existe
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            print(f"Error: El usuario '{username}' ya existe.")
            return

        # Insertar usuario admin
        cursor.execute(
            "INSERT INTO users (username, hashed_password, role, is_active) VALUES (?, ?, ?, ?)",
            (username, hashed, 'admin', 1)
        )
        conn.commit()
        print(f"Éxito: Usuario Administrador '{username}' creado correctamente.")
    except Exception as e:
        print(f"Error fatal: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("--- Generador de Usuario Administrador ---")
    user = input("Ingresa nombre de usuario: ")
    pwd = input("Ingresa contraseña: ")
    create_admin_user(user, pwd)
