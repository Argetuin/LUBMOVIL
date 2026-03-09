@echo off
echo Iniciando entorno virtual...
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat
echo Instalando dependencias...
pip install -r requirements.txt
echo Arrancando Servidor LUB-MOVIL...
uvicorn app.main:app --reload
