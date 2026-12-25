"""Crea banco.db: ejecuta sql/esquema.sql y genera datos iniciales.

Uso:  python db/crear_bd.py [n_clientes]      (por defecto 60, minimo 50)
Los datos son pseudoaleatorios con semilla fija: siempre se obtiene la misma BD.
"""
import random
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_BD = RAIZ / "db" / "banco.db"
RUTA_SQL = RAIZ / "sql" / "esquema.sql"

NOMBRES = ["Camila", "Andres", "Valentina", "Juan", "Sofia", "Carlos", "Laura",
           "Santiago", "Daniela", "Felipe", "Maria", "Sebastian", "Paula", "Diego",
           "Natalia", "Mateo", "Juliana", "Nicolas", "Isabella", "David",
           "Lucia", "Esteban", "Mariana", "Jorge", "Alejandra", "Luis", "Carolina",
           "Miguel", "Andrea", "Ricardo"]
APELLIDOS = ["Rios", "Pico", "Baez", "Gomez", "Martinez", "Rodriguez", "Lopez",
             "Garcia", "Hernandez", "Perez", "Sanchez", "Ramirez", "Torres", "Diaz",
             "Vargas", "Castro", "Moreno", "Ortiz", "Silva", "Rojas", "Medina",
             "Cardona", "Quintero", "Salazar", "Marin", "Ospina", "Giraldo",
             "Valencia", "Zapata", "Cruz"]


def crear_bd(ruta=RUTA_BD, n_clientes=60, semilla=42):
    n_clientes = max(50, n_clientes)
    rnd = random.Random(semilla)
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ruta)
    conn.executescript(RUTA_SQL.read_text(encoding="utf-8"))

    documentos = rnd.sample(range(10_000_000, 1_200_000_000), n_clientes)
    numero_cuenta = 1_000_000_000
    for doc in documentos:
        nombre, apellido = rnd.choice(NOMBRES), rnd.choice(APELLIDOS)
        tel = "3" + str(rnd.randint(0, 2)) + str(rnd.randint(10_000_000, 99_999_999))
        cur = conn.execute(
            "INSERT INTO clientes (documento, nombre, apellido, telefono) VALUES (?,?,?,?)",
            (doc, nombre, apellido, tel))
        cid = cur.lastrowid
        tipos = ["AHORROS"] if rnd.random() < 0.6 else ["AHORROS", "CORRIENTE"]
        if rnd.random() < 0.1:
            tipos = ["CORRIENTE"]
        for tipo in tipos:
            numero_cuenta += 1
            saldo = round(rnd.uniform(50_000, 15_000_000), 2)
            conn.execute("INSERT INTO cuentas (numero, tipo, saldo, cliente_id) VALUES (?,?,?,?)",
                         (numero_cuenta, tipo, saldo, cid))
    conn.commit()
    total = conn.execute("SELECT COUNT(*) FROM clientes").fetchone()[0]
    cuentas = conn.execute("SELECT COUNT(*) FROM cuentas").fetchone()[0]
    conn.close()
    return total, cuentas


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    c, k = crear_bd(n_clientes=n)
    print(f"Base de datos creada en {RUTA_BD}: {c} clientes, {k} cuentas.")
