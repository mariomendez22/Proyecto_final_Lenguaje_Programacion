# Sistema de inventario

## Estructura

```text
Inventario/
├── Cliente/
│   ├── main.py
│   ├── dao.py
│   ├── comunicacion.py
│   ├── servicio_divisas.py
│   └── requirements.txt
├── Servidor/
│   ├── api.py
│   ├── db.py
│   ├── socket_server.py
│   ├── servicio_divisas.py
│   └── requirements.txt
└── base_datos/
    └── migracion_divisas.sql
```

## Antes de iniciar

1. Haz un respaldo de la base de datos `pruebas_inventario`.
2. Ejecuta **una sola vez** `base_datos/migracion_divisas.sql` sobre esa base (si aún no la ejecutaste).\n3. Ejecuta **una sola vez** `base_datos/crear_movimientos.sql` para crear el historial de entradas y salidas.
4. Conserva tu archivo `config_server.py` y su configuración actual junto a `Servidor/db.py`. No se incluyen credenciales en este ZIP.
5. El cliente usa por defecto `http://69.48.183.13:8025`. Si cambia la dirección, define `INVENTARIO_API_URL`.

## Servidor Ubuntu

Desde la carpeta `Servidor`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --host 0.0.0.0 --port 8025
```

La API REST escucha en el puerto **8025** y el servidor TCP de notificaciones en el **8027**. MySQL permanece accesible solo desde el backend.

Comprueba `http://IP_DEL_SERVIDOR:8025/health` y `http://IP_DEL_SERVIDOR:8025/docs`.

## Cliente

Desde la carpeta `Cliente`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Interfaz QFluentWidgets

La interfaz utiliza QFluentWidgets con PySide6: navegación lateral Fluent, controles modernos de texto y selección, botones Fluent, tarjetas y un encabezado superior. En Movimientos se muestran indicadores calculados a partir de los productos y del historial cargado. La aplicación conserva los módulos, DAOs, API REST y comunicación TCP existentes.

Si QFluentWidgets no se encuentra instalado, el código tiene controles nativos de PySide6 como respaldo visual básico. Para instalar la biblioteca, ejecuta `pip install PySide6-Fluent-Widgets` dentro del entorno virtual del cliente. Revisa la licencia GPLv3 para proyectos no comerciales y las condiciones de licencia comercial si el sistema se distribuye comercialmente.

## Conversión de divisas

En alta y modificación de productos se captura el importe y la moneda original. El backend consulta Frankfurter y guarda el precio convertido a MXN, el importe original, la moneda, la tasa y la fecha de conversión. Para MXN utiliza tasa 1 sin consultar el servicio externo.

## Pruebas recomendadas

Prueba primero en un entorno de pruebas o después del respaldo. Verifica `/health`, el acceso a `/docs`, alta/modificación/eliminación de categorías, proveedores y productos, la conversión de moneda y la conexión de dos clientes TCP simultáneos.

**Nota:** esta entrega compacta reorganiza los archivos y valida la sintaxis de Python. No se ha ejecutado una prueba integrada contra tu MySQL, el servidor Ubuntu ni Frankfurter. Verifica también que el método de hash de las contraseñas del login coincida con el que utiliza tu base actual antes de sustituir el backend.


## Módulo de movimientos

El menú **Movimientos** permite registrar entradas y salidas de productos, indicar cantidad, motivo y observaciones, y consultar el historial. Cada registro guarda fecha y usuario. La operación actualiza la existencia y guarda el movimiento dentro de una sola transacción MySQL; una salida mayor al stock disponible se rechaza. Los movimientos también generan notificaciones TCP a los clientes conectados.

Antes de usar el módulo, respalda la base de datos y ejecuta `base_datos/crear_movimientos.sql` una sola vez. Después reinicia la API FastAPI para cargar los nuevos endpoints.


## Organización del cliente

La interfaz está separada en `Cliente/ui/`: `login.py`, `menu.py`, `catalogos.py`, `productos.py`, `movimientos.py` y `comunicacion.py`. Los controles compartidos y mensajes están en `componentes.py`; el tema visual está en `estilos.py`. `Cliente/main.py` queda como punto de entrada.

## Alertas automáticas de stock bajo

- Cada producto tiene un campo `stock_minimo` configurable desde Productos.
- La API expone `GET /api/alertas/stock-bajo`, que devuelve productos con `existencia <= stock_minimo`.
- El cliente ejecuta `MonitorStockBajo` en un `QThread`, consulta cada 10 segundos y permite solicitar una consulta inmediata al abrir Alertas o pulsar Actualizar ahora.
- Aplicar una sola vez `base_datos/migracion_stock_minimo.sql` en la base `pruebas_inventario` antes de iniciar la versión actualizada.
