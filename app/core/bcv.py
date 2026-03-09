import requests
from typing import Optional, Dict, Any

URL_OFICIAL = "https://ve.dolarapi.com/v1/dolares/oficial"
URL_PARALELO = "https://ve.dolarapi.com/v1/dolares/paralelo"
URL_EURO_OFICIAL = "https://ve.dolarapi.com/v1/euros/oficial"

def get_dolar_rates() -> Optional[Dict[str, Any]]:
    """
    Consulta la API ve.dolarapi.com para obtener las tasas del dólar oficial, paralelo y euro oficial.
    Retorna un diccionario con las tasas si es exitoso, o None si hay un error crítico.
    """
    rates = {}
    
    # Consultar Oficial
    try:
        res_oficial = requests.get(URL_OFICIAL, timeout=5)
        res_oficial.raise_for_status()
        data_oficial = res_oficial.json()
        rates["oficial"] = {
            "tasa": data_oficial.get("promedio"),
            "fecha": data_oficial.get("fechaActualizacion")
        }
    except requests.exceptions.RequestException as e:
        print(f"Error consultando DolarAPI (Oficial): {e}")
        rates["oficial"] = None

    # Consultar Paralelo
    try:
        res_paralelo = requests.get(URL_PARALELO, timeout=5)
        res_paralelo.raise_for_status()
        data_paralelo = res_paralelo.json()
        rates["paralelo"] = {
            "tasa": data_paralelo.get("promedio"),
            "fecha": data_paralelo.get("fechaActualizacion")
        }
    except requests.exceptions.RequestException as e:
        print(f"Error consultando DolarAPI (Paralelo): {e}")
        rates["paralelo"] = None

    # Consultar Euro
    try:
        res_euro = requests.get(URL_EURO_OFICIAL, timeout=5)
        res_euro.raise_for_status()
        data_euro = res_euro.json()
        rates["euro"] = {
            "tasa": data_euro.get("promedio"),
            "fecha": data_euro.get("fechaActualizacion")
        }
    except requests.exceptions.RequestException as e:
        print(f"Error consultando DolarAPI (Euro): {e}")
        rates["euro"] = None
    
    # Si todas fallaron, retornar None para mantener el manejo de errores
    if not rates.get("oficial") and not rates.get("paralelo") and not rates.get("euro"):
        return None
        
    return rates
