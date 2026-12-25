PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS movimientos;
DROP TABLE IF EXISTS cuentas;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    documento INTEGER NOT NULL UNIQUE,
    nombre    TEXT    NOT NULL,
    apellido  TEXT    NOT NULL,
    telefono  TEXT
);

CREATE TABLE cuentas (
    numero     INTEGER PRIMARY KEY,
    tipo       TEXT    NOT NULL CHECK (tipo IN ('AHORROS', 'CORRIENTE')),
    saldo      REAL    NOT NULL DEFAULT 0 CHECK (saldo >= 0),
    cliente_id INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE
);

CREATE TABLE movimientos (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta    INTEGER NOT NULL REFERENCES cuentas(numero) ON DELETE CASCADE,
    tipo             TEXT    NOT NULL CHECK (tipo IN ('DEPOSITO', 'RETIRO')),
    monto            REAL    NOT NULL CHECK (monto > 0),
    saldo_resultante REAL    NOT NULL,
    fecha            TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
