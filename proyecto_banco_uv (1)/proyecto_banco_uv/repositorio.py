"""Acceso a SQLite (capa de persistencia)."""
import sqlite3
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parent / "db" / "banco.db"


def conectar():
    conn = sqlite3.connect(RUTA_BD)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def cargar_clientes(conn):
    filas = conn.execute(
        "SELECT id, documento, nombre, apellido, telefono FROM clientes ORDER BY id")
    return [dict(f) for f in filas]


def cuentas_de(conn, cliente_id):
    filas = conn.execute(
        "SELECT numero, tipo, saldo FROM cuentas WHERE cliente_id = ? ORDER BY numero",
        (cliente_id,))
    return [dict(f) for f in filas]


def todas_las_cuentas(conn):
    filas = conn.execute(
        "SELECT c.numero, c.tipo, c.saldo, cl.documento, cl.nombre, cl.apellido "
        "FROM cuentas c JOIN clientes cl ON cl.id = c.cliente_id")
    return [dict(f) for f in filas]


def insertar_cliente(conn, documento, nombre, apellido, telefono):
    cur = conn.execute(
        "INSERT INTO clientes (documento, nombre, apellido, telefono) VALUES (?,?,?,?)",
        (documento, nombre, apellido, telefono))
    conn.commit()
    return cur.lastrowid


def crear_cuenta(conn, cliente_id, tipo, saldo_inicial=0.0):
    fila = conn.execute("SELECT MAX(numero) FROM cuentas").fetchone()[0]
    numero = (fila or 1_000_000_000) + 1
    conn.execute("INSERT INTO cuentas (numero, tipo, saldo, cliente_id) VALUES (?,?,?,?)",
                 (numero, tipo, saldo_inicial, cliente_id))
    conn.commit()
    return numero


def eliminar_cliente(conn, cliente_id):
    """Borra cliente y, por ON DELETE CASCADE, sus cuentas y movimientos."""
    conn.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    conn.commit()


def cuenta(conn, numero):
    f = conn.execute("SELECT numero, tipo, saldo, cliente_id FROM cuentas WHERE numero = ?",
                     (numero,)).fetchone()
    return dict(f) if f else None


def mover(conn, numero, tipo, monto):
    """Deposito o retiro. Devuelve el nuevo saldo; lanza ValueError si no es valido."""
    c = cuenta(conn, numero)
    if c is None:
        raise ValueError("La cuenta no existe.")
    if monto <= 0:
        raise ValueError("El monto debe ser positivo.")
    nuevo = c["saldo"] + monto if tipo == "DEPOSITO" else c["saldo"] - monto
    if nuevo < 0:
        raise ValueError("Saldo insuficiente.")
    conn.execute("UPDATE cuentas SET saldo = ? WHERE numero = ?", (nuevo, numero))
    conn.execute(
        "INSERT INTO movimientos (numero_cuenta, tipo, monto, saldo_resultante) VALUES (?,?,?,?)",
        (numero, tipo, monto, nuevo))
    conn.commit()
    return nuevo


def historial(conn, numero):
    filas = conn.execute(
        "SELECT fecha, tipo, monto, saldo_resultante FROM movimientos "
        "WHERE numero_cuenta = ? ORDER BY id", (numero,))
    return [dict(f) for f in filas]
