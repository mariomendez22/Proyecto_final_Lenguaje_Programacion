
from contextlib import asynccontextmanager
import hashlib
import os
from decimal import Decimal
from fastapi import FastAPI, APIRouter, HTTPException, Header, Request
from pydantic import BaseModel, Field
from db import query, transaction
from servicio_divisas import convertir_a_mxn
from socket_server import SocketNotificationServer

class LoginSolicitud(BaseModel):
    usuario: str
    contrasena: str

class CategoriaSolicitud(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    descripcion: str | None = Field(default=None, max_length=250)

class ProveedorSolicitud(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    telefono: str | None = None
    correo: str | None = None
    direccion: str | None = None

class ProductoSolicitud(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    precioOriginal: Decimal = Field(gt=0)
    monedaOriginal: str = Field(min_length=3, max_length=3)
    existencia: int = Field(ge=0)
    stockMinimo: int = Field(default=5, ge=0)
    idCategoria: int
    idProveedor: int

def notificar(request, entidad, accion, detalles=None, usuario="desconocido"):
    server = getattr(request.app.state, "socket_server", None)
    if server:
        data = dict(detalles or {})
        data["usuario"] = (usuario or "desconocido").strip()[:50]
        server.broadcast("inventory.changed", entidad, accion, data)

@asynccontextmanager
async def lifespan(app: FastAPI):
    server = SocketNotificationServer(os.getenv("TCP_HOST", "0.0.0.0"),
                                      int(os.getenv("TCP_PORT", "8027")))
    server.start()
    app.state.socket_server = server
    try:
        yield
    finally:
        server.stop()

app = FastAPI(title="Sistema de Inventario API", version="3.0.0", lifespan=lifespan)

@app.get("/")
def inicio():
    return {"servicio": "Sistema de Inventario API", "estado": "activo", "documentacion": "/docs"}

@app.get("/health")
def health():
    query("SELECT 1 AS ok", one=True)
    return {"api": "ok", "mysql": "ok", "database": "pruebas_inventario", "tcp": "ok"}

@app.post("/api/login")
def login(p: LoginSolicitud):
    digest = hashlib.sha256(p.contrasena.encode("utf-8")).digest()
    usuario = query(
        "SELECT id_usuario AS IdUsuario,nombre AS Nombre,usuario AS NombreUsuario "
        "FROM Usuario WHERE usuario=%s AND contrasena_hash=%s",
        (p.usuario, digest), True)
    if not usuario:
        return {"autenticado": False}
    return {"autenticado": True, "usuario": usuario}

# Categorías
def existe_categoria(i):
    return query("SELECT id_categoria FROM Categoria WHERE id_categoria=%s", (i,), True) is not None

@app.get("/api/categorias")
def listar_categorias():
    return query("SELECT id_categoria AS IdCategoria,nombre AS Nombre,descripcion AS Descripcion FROM Categoria ORDER BY id_categoria")

@app.post("/api/categorias", status_code=201)
def agregar_categoria(p: CategoriaSolicitud, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    try:
        query("INSERT INTO Categoria(nombre,descripcion) VALUES (%s,%s)", (p.nombre, p.descripcion))
    except Exception as exc:
        raise HTTPException(409, detail="No se pudo agregar la categoría; revisa que el nombre no esté repetido.") from exc
    notificar(request, "categoria", "created", {"nombre": p.nombre}, usuario)
    return {"ok": True}

@app.put("/api/categorias/{i}")
def modificar_categoria(i: int, p: CategoriaSolicitud, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    if not existe_categoria(i): raise HTTPException(404, detail="Categoría no encontrada")
    try:
        query("UPDATE Categoria SET nombre=%s,descripcion=%s WHERE id_categoria=%s", (p.nombre, p.descripcion, i))
    except Exception as exc:
        raise HTTPException(409, detail="No se pudo modificar la categoría; revisa que el nombre no esté repetido.") from exc
    notificar(request, "categoria", "updated", {"id": i, "nombre": p.nombre}, usuario)
    return {"ok": True}

@app.delete("/api/categorias/{i}")
def eliminar_categoria(i: int, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    if not existe_categoria(i): raise HTTPException(404, detail="Categoría no encontrada")
    try: query("DELETE FROM Categoria WHERE id_categoria=%s", (i,))
    except Exception as exc: raise HTTPException(400, detail="No se puede eliminar: hay productos relacionados.") from exc
    notificar(request, "categoria", "deleted", {"id": i}, usuario)
    return {"ok": True}

# Proveedores
def existe_proveedor(i):
    return query("SELECT id_proveedor FROM Proveedor WHERE id_proveedor=%s", (i,), True) is not None

@app.get("/api/proveedores")
def listar_proveedores():
    return query("SELECT id_proveedor AS IdProveedor,nombre AS Nombre,telefono AS Telefono,correo AS Correo,direccion AS Direccion FROM Proveedor ORDER BY id_proveedor")

@app.post("/api/proveedores", status_code=201)
def agregar_proveedor(p: ProveedorSolicitud, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    query("INSERT INTO Proveedor(nombre,telefono,correo,direccion) VALUES (%s,%s,%s,%s)",
          (p.nombre, p.telefono, p.correo, p.direccion))
    notificar(request, "proveedor", "created", {"nombre": p.nombre}, usuario)
    return {"ok": True}

@app.put("/api/proveedores/{i}")
def modificar_proveedor(i: int, p: ProveedorSolicitud, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    if not existe_proveedor(i): raise HTTPException(404, detail="Proveedor no encontrado")
    query("UPDATE Proveedor SET nombre=%s,telefono=%s,correo=%s,direccion=%s WHERE id_proveedor=%s",
          (p.nombre, p.telefono, p.correo, p.direccion, i))
    notificar(request, "proveedor", "updated", {"id": i, "nombre": p.nombre}, usuario)
    return {"ok": True}

@app.delete("/api/proveedores/{i}")
def eliminar_proveedor(i: int, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    if not existe_proveedor(i): raise HTTPException(404, detail="Proveedor no encontrado")
    try: query("DELETE FROM Proveedor WHERE id_proveedor=%s", (i,))
    except Exception as exc: raise HTTPException(400, detail="No se puede eliminar: hay productos relacionados.") from exc
    notificar(request, "proveedor", "deleted", {"id": i}, usuario)
    return {"ok": True}

# Movimientos de inventario: entradas y salidas
class MovimientoSolicitud(BaseModel):
    idProducto: int
    tipo: str = Field(pattern="^(ENTRADA|SALIDA)$")
    cantidad: int = Field(gt=0, le=2147483647)
    motivo: str = Field(min_length=2, max_length=120)
    observaciones: str | None = Field(default=None, max_length=500)

@app.get("/api/movimientos")
def listar_movimientos():
    return query(
        "SELECT m.id_movimiento AS IdMovimiento,m.id_producto AS IdProducto,"
        "p.nombre AS Producto,m.tipo AS Tipo,m.cantidad AS Cantidad,m.motivo AS Motivo,"
        "m.observaciones AS Observaciones,m.usuario AS Usuario,m.fecha AS Fecha,"
        "p.existencia AS ExistenciaActual "
        "FROM MovimientoInventario m INNER JOIN Producto p ON p.id_producto=m.id_producto "
        "ORDER BY m.fecha DESC,m.id_movimiento DESC"
    )

@app.post("/api/movimientos", status_code=201)
def registrar_movimiento(p: MovimientoSolicitud, request: Request,
                         usuario: str | None = Header(default=None, alias="X-Usuario")):
    actor = (usuario or "desconocido").strip()[:100]

    def aplicar(cur):
        cur.execute(
            "SELECT id_producto,nombre,existencia FROM Producto WHERE id_producto=%s FOR UPDATE",
            (p.idProducto,)
        )
        producto = cur.fetchone()
        if not producto:
            raise HTTPException(404, detail="El producto seleccionado no existe")

        stock_anterior = int(producto["existencia"])
        if p.tipo == "SALIDA" and p.cantidad > stock_anterior:
            raise HTTPException(
                400,
                detail=f"Existencia insuficiente. Disponible: {stock_anterior}; solicitado: {p.cantidad}."
            )
        nuevo_stock = stock_anterior + p.cantidad if p.tipo == "ENTRADA" else stock_anterior - p.cantidad

        cur.execute(
            "INSERT INTO MovimientoInventario "
            "(id_producto,tipo,cantidad,motivo,observaciones,usuario) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (p.idProducto,p.tipo,p.cantidad,p.motivo.strip(),p.observaciones,actor)
        )
        movimiento_id = cur.lastrowid
        cur.execute(
            "UPDATE Producto SET existencia=%s WHERE id_producto=%s",
            (nuevo_stock,p.idProducto)
        )
        return {
            "idMovimiento": movimiento_id,
            "producto": producto["nombre"],
            "tipo": p.tipo,
            "cantidad": p.cantidad,
            "existenciaAnterior": stock_anterior,
            "existenciaNueva": nuevo_stock
        }

    try:
        resultado = transaction(aplicar)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(500, detail="No se pudo registrar el movimiento de inventario.") from exc

    notificar(
        request, "movimiento", "created",
        {"nombre": resultado["producto"], "tipo": p.tipo,
         "cantidad": p.cantidad, "existencia": resultado["existenciaNueva"]},
        actor
    )
    return {"ok": True, "mensaje": "Movimiento registrado correctamente", **resultado}


# Productos y conversión de divisas
PRODUCTOS_SQL = (
    "SELECT p.id_producto AS IdProducto,p.nombre AS Nombre,p.precio AS Precio,"
    "p.precio_original AS PrecioOriginal,p.moneda_original AS MonedaOriginal,"
    "p.tipo_cambio AS TipoCambio,p.fecha_conversion AS FechaConversion,"
    "p.existencia AS Existencia,p.stock_minimo AS StockMinimo,p.id_categoria AS IdCategoria,p.id_proveedor AS IdProveedor,"
    "c.nombre AS Categoria,pr.nombre AS Proveedor FROM Producto p "
    "INNER JOIN Categoria c ON p.id_categoria=c.id_categoria "
    "INNER JOIN Proveedor pr ON p.id_proveedor=pr.id_proveedor"
)

def existe_producto(i):
    return query("SELECT id_producto FROM Producto WHERE id_producto=%s", (i,), True) is not None

def validar_relaciones(p):
    if not query("SELECT id_categoria FROM Categoria WHERE id_categoria=%s", (p.idCategoria,), True):
        raise HTTPException(400, detail="La categoría seleccionada no existe")
    if not query("SELECT id_proveedor FROM Proveedor WHERE id_proveedor=%s", (p.idProveedor,), True):
        raise HTTPException(400, detail="El proveedor seleccionado no existe")

def convertir(p):
    moneda = p.monedaOriginal.upper()
    if moneda not in {"MXN","USD","EUR","GBP","JPY","CAD","CHF","CNY","BRL","ARS","CLP","COP","PEN","AUD","NZD","INR","KRW","SEK","NOK","DKK","PLN","CZK","HUF","TRY","ZAR","SGD","HKD","IDR","ILS","THB","PHP","ISK","RON","BGN"}:
        raise HTTPException(400, detail="Moneda no permitida o no soportada")
    try:
        return convertir_a_mxn(Decimal(p.precioOriginal), moneda)
    except RuntimeError as exc:
        raise HTTPException(502, detail=str(exc)) from exc

@app.get("/api/alertas/stock-bajo")
def listar_alertas_stock_bajo():
    """Devuelve productos cuya existencia está en o por debajo de su mínimo."""
    return query(
        "SELECT p.id_producto AS IdProducto,p.nombre AS Nombre, p.existencia AS Existencia, "
        "p.stock_minimo AS StockMinimo, (p.stock_minimo-p.existencia) AS Faltante, "
        "c.nombre AS Categoria,pr.nombre AS Proveedor "
        "FROM Producto p LEFT JOIN Categoria c ON p.id_categoria=c.id_categoria "
        "LEFT JOIN Proveedor pr ON p.id_proveedor=pr.id_proveedor "
        "WHERE p.existencia <= p.stock_minimo ORDER BY (p.stock_minimo-p.existencia) DESC, p.nombre"
    )

@app.get("/api/productos")
def listar_productos():
    return query(PRODUCTOS_SQL + " ORDER BY p.id_producto")

@app.get("/api/productos/{i}")
def obtener_producto(i: int):
    producto = query(PRODUCTOS_SQL + " WHERE p.id_producto=%s", (i,), True)
    if not producto: raise HTTPException(404, detail="Producto no encontrado")
    return producto

def respuesta_conversion(p, conversion):
    return {"precioMXN": str(conversion["precio_mxn"]),
            "tipoCambio": str(conversion["tipo_cambio"]),
            "monedaOriginal": p.monedaOriginal.upper(),
            "precioOriginal": str(p.precioOriginal),
            "fechaConversion": conversion["fecha_conversion"].isoformat()}

@app.post("/api/productos", status_code=201)
def agregar_producto(p: ProductoSolicitud, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    validar_relaciones(p)
    conversion = convertir(p)
    query(
        "INSERT INTO Producto(nombre,precio,precio_original,moneda_original,tipo_cambio,fecha_conversion,existencia,stock_minimo,id_categoria,id_proveedor) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (p.nombre, conversion["precio_mxn"], p.precioOriginal, p.monedaOriginal.upper(),
         conversion["tipo_cambio"], conversion["fecha_conversion"], p.existencia, p.stockMinimo, p.idCategoria, p.idProveedor))
    notificar(request, "producto", "created", {"nombre": p.nombre}, usuario)
    return {"ok": True, "mensaje": "Producto agregado correctamente", "conversion": respuesta_conversion(p, conversion)}

@app.put("/api/productos/{i}")
def modificar_producto(i: int, p: ProductoSolicitud, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    if not existe_producto(i): raise HTTPException(404, detail="Producto no encontrado")
    validar_relaciones(p)
    conversion = convertir(p)
    query(
        "UPDATE Producto SET nombre=%s,precio=%s,precio_original=%s,moneda_original=%s,tipo_cambio=%s,fecha_conversion=%s,"
        "existencia=%s,stock_minimo=%s,id_categoria=%s,id_proveedor=%s WHERE id_producto=%s",
        (p.nombre, conversion["precio_mxn"], p.precioOriginal, p.monedaOriginal.upper(),
         conversion["tipo_cambio"], conversion["fecha_conversion"], p.existencia, p.stockMinimo, p.idCategoria, p.idProveedor, i))
    notificar(request, "producto", "updated", {"id": i, "nombre": p.nombre}, usuario)
    return {"ok": True, "mensaje": "Producto modificado correctamente", "conversion": respuesta_conversion(p, conversion)}

@app.delete("/api/productos/{i}")
def eliminar_producto(i: int, request: Request, usuario: str | None = Header(default=None, alias="X-Usuario")):
    if not existe_producto(i): raise HTTPException(404, detail="Producto no encontrado")
    query("DELETE FROM Producto WHERE id_producto=%s", (i,))
    notificar(request, "producto", "deleted", {"id": i}, usuario)
    return {"ok": True}
