"""Consulta Frankfurter en cada alta/modificación de producto."""
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
import requests

URL = "https://api.frankfurter.dev/v1/latest"

def convertir_a_mxn(precio_original: Decimal, moneda: str):
    moneda = moneda.upper()
    if moneda == "MXN":
        tasa = Decimal("1")
    else:
        try:
            response = requests.get(URL, params={"base": moneda, "symbols": "MXN"}, timeout=12)
            response.raise_for_status()
            tasa = Decimal(str(response.json()["rates"]["MXN"]))
        except (requests.RequestException, KeyError, ValueError) as exc:
            raise RuntimeError(f"No fue posible consultar el tipo de cambio {moneda}/MXN: {exc}") from exc
    precio_mxn = (precio_original * tasa).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if precio_mxn > Decimal("99999999.99"):
        raise RuntimeError("El precio convertido supera el máximo permitido por la columna Producto.precio")
    return {
        "precio_mxn": precio_mxn,
        "tipo_cambio": tasa,
        "fecha_conversion": datetime.now(timezone.utc).replace(tzinfo=None)
    }
