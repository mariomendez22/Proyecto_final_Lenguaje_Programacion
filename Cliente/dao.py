import os """Cliente de acceso a datos: toda operación se realiza mediante FastAPI."""
import requests

API_URL = os.getenv("INVENTARIO_API_URL", "http://69.48.183.13:8025").rstrip("/")
USUARIO_ACTUAL = "desconocido"
TIMEOUT = 20

def establecer_usuario_actual(usuario):
    global USUARIO_ACTUAL
    USUARIO_ACTUAL = str(usuario or "desconocido").strip() or "desconocido"

def _request(method, path, **kwargs):
    headers = dict(kwargs.pop("headers", {}) or {})
    if method.upper() in ("POST", "PUT", "PATCH", "DELETE"):
        headers["X-Usuario"] = USUARIO_ACTUAL
    try:
        response = requests.request(method, f"{API_URL}{path}", headers=headers,
                                    timeout=TIMEOUT, **kwargs)
        if not response.ok:
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text
            if isinstance(detail, dict):
                detail = detail.get("mensaje", str(detail))
            raise RuntimeError(f"API {response.status_code}: {detail}")
        if response.status_code == 204 or not response.content:
            return {"ok": True}
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"No se pudo conectar con la API ({API_URL}): {exc}") from exc

class CRUDBase: """Clase padre con operaciones CRUD comunes para recursos de la API."""

    def __init__(self, endpoint):
        self.endpoint = endpoint.rstrip("/")

    def listar(self):
        return _request("GET", self.endpoint)

    def agregar(self, datos):
        return _request("POST", self.endpoint, json=datos)

    def modificar(self, identificador, datos):
        return _request("PUT", f"{self.endpoint}/{identificador}", json=datos)

    def eliminar(self, identificador):
        return _request("DELETE", f"{self.endpoint}/{identificador}")


class CategoriaDAO(CRUDBase):
    def __init__(self):
        super().__init__("/api/categorias")

    def agregar(self, nombre, descripcion):
        return super().agregar({"nombre": nombre, "descripcion": descripcion})

    def modificar(self, i, nombre, descripcion):
        datos = {"nombre": nombre, "descripcion": descripcion}
        return super().modificar(i, datos)

class ProveedorDAO(CRUDBase):
    def __init__(self):
        super().__init__("/api/proveedores")

    def agregar(self, nombre, telefono, correo, direccion):
        datos = {"nombre": nombre, "telefono": telefono,
                "correo": correo, "direccion": direccion}
        return super().agregar(datos)

    def modificar(self, i, nombre, telefono, correo, direccion):
        datos = {"nombre": nombre, "telefono": telefono,
                "correo": correo, "direccion": direccion}
        return super().modificar(i, datos)

class ProductoDAO(CRUDBase):
    def __init__(self):
        super().__init__("/api/productos")

    def obtener(self, i):
        return _request("GET", f"{self.endpoint}/{i}")

    def alertas_stock_bajo(self):
        return _request("GET", "/api/alertas/stock-bajo")

    def agregar(self, nombre, precio_original, moneda_original, existencia, stock_minimo, categoria, proveedor):
        datos = {"nombre": nombre, "precioOriginal": precio_original,
                "monedaOriginal": moneda_original, "existencia": existencia, "stockMinimo": stock_minimo,
                "idCategoria": categoria, "idProveedor": proveedor}
        return super().agregar(datos)

    def modificar(self, i, nombre, precio_original, moneda_original, existencia, stock_minimo, categoria, proveedor):
        datos = {"nombre": nombre, "precioOriginal": precio_original,
                "monedaOriginal": moneda_original, "existencia": existencia, "stockMinimo": stock_minimo,
                "idCategoria": categoria, "idProveedor": proveedor}
        return super().modificar(i, datos)

class MovimientoDAO(CRUDBase):
    def __init__(self):
        super().__init__("/api/movimientos")

    def registrar(self, producto, tipo, cantidad, motivo, observaciones=""):
        return _request("POST", "/api/movimientos", json={
            "idProducto": producto, "tipo": tipo, "cantidad": cantidad,
            "motivo": motivo, "observaciones": observaciones or None
        })

def validar_usuario(usuario, contrasena):
    result = _request("POST", "/api/login", json={"usuario": usuario, "contrasena": contrasena})
    return result.get("usuario") if result.get("autenticado") else None
