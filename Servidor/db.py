"""Conexión MySQL exclusiva para el backend FastAPI."""
import mysql.connector
from config_server import DB_CONFIG

def connect():
    return mysql.connector.connect(**DB_CONFIG)

def query(sql, params=(), one=False):
    cn = connect()
    cur = None
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(sql, params)
        if cur.with_rows:
            return cur.fetchone() if one else cur.fetchall()
        cn.commit()
        return cur.rowcount
    except Exception:
        cn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        cn.close()


def transaction(operation):
    """Ejecuta varias consultas dentro de una única transacción MySQL."""
    cn = connect()
    cur = None
    try:
        cur = cn.cursor(dictionary=True)
        result = operation(cur)
        cn.commit()
        return result
    except Exception:
        cn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        cn.close()
