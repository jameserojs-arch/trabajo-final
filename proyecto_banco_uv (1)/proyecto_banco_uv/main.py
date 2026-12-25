"""Banco UV - menu principal.  Ejecutar:  python main.py"""
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "db"))

import repositorio as repo
from busquedas import busqueda_binaria, busqueda_lineal, experimento, imprimir_experimento
from crear_bd import crear_bd
from lista_doble import ListaDoble
from merge_sort import clave_apellido_nombre, exportar_csv, merge_sort

SALIDA = RAIZ / "salida"


# utilidades
def leer(msg):
    try:
        return input(msg).strip()
    except EOFError:
        print("\n(Fin de la entrada)")
        sys.exit(0)


def leer_entero(msg):
    while True:
        t = leer(msg)
        if t.isdigit():
            return int(t)
        print("  Ingrese solo digitos.")


def leer_monto(msg):
    while True:
        try:
            v = float(leer(msg).replace(",", "."))
            if v > 0:
                return v
        except ValueError:
            pass
        print("  Ingrese un monto positivo.")


def confirmar(pregunta):
    """Pide s/n. Solo 's' autoriza; cualquier otra cosa se toma como 'no'."""
    while True:
        r = leer(f"{pregunta} (s/n): ").lower()
        if r in ("s", "n"):
            return r == "s"
        print("  Responda 's' o 'n'.")


def dinero(x):
    return f"${x:,.2f}"


def mostrar_cliente(c, cuentas=None):
    print(f"  Documento: {c['documento']} | {c['nombre']} {c['apellido']} | Tel: {c['telefono']}")
    for k in cuentas or []:
        print(f"     Cuenta {k['numero']} [{k['tipo']}] saldo: {dinero(k['saldo'])}")


def pedir_lista(estado):
    if estado["lista"] is None:
        print("Primero cargue la lista (opcion 2).")
        return None
    return estado["lista"]


# operaciones
def op_crear_bd(estado):
    n = leer("Cantidad de clientes a generar (minimo 50) [60]: ")
    total, cuentas = crear_bd(n_clientes=int(n) if n.isdigit() else 60)
    estado["lista"] = None
    print(f"BD regenerada: {total} clientes, {cuentas} cuentas. Recargue la lista (opcion 2).")


def op_cargar(estado):
    with repo.conectar() as conn:
        estado["lista"] = ListaDoble.desde_clientes(repo.cargar_clientes(conn))
    print(f"Lista doble cargada con {len(estado['lista'])} clientes.")


def op_adelante(estado, limite=15):
    lista = pedir_lista(estado)
    if lista:
        print(f"Cabeza -> cola (primeros {limite} de {len(lista)}):")
        for i, c in enumerate(lista.recorrer_adelante()):
            if i == limite:
                print("  ..."); break
            print(f"  {i + 1:>3}. {c['documento']}  {c['apellido']}, {c['nombre']}")


def op_atras(estado, limite=15):
    lista = pedir_lista(estado)
    if lista:
        print(f"Cola -> cabeza (primeros {limite} de {len(lista)}):")
        for i, c in enumerate(lista.recorrer_atras()):
            if i == limite:
                print("  ..."); break
            print(f"  {len(lista) - i:>3}. {c['documento']}  {c['apellido']}, {c['nombre']}")


def op_agregar(estado):
    lista = pedir_lista(estado)
    if not lista:
        return
    doc = leer_entero("Documento: ")
    if lista.buscar(doc)[0]:
        print("Ya existe un cliente con ese documento."); return
    nombre, apellido = leer("Nombre: "), leer("Apellido: ")
    tel = leer("Telefono: ")
    if not nombre or not apellido:
        print("Nombre y apellido son obligatorios."); return
    tipo = ""
    while tipo not in ("A", "C"):
        tipo = leer("Tipo de cuenta inicial [A]horros / [C]orriente: ").upper()
    saldo = float(leer_entero("Saldo inicial (entero): "))
    with repo.conectar() as conn:
        try:
            cid = repo.insertar_cliente(conn, doc, nombre, apellido, tel)
        except sqlite3.IntegrityError as e:
            print("No se pudo insertar:", e); return
        num = repo.crear_cuenta(conn, cid, "AHORROS" if tipo == "A" else "CORRIENTE", saldo)
    lista.insertar_final({"id": cid, "documento": doc, "nombre": nombre,
                          "apellido": apellido, "telefono": tel})
    print(f"Cliente agregado (BD y lista). Cuenta creada: {num}.")


def op_consultar(estado):
    lista = pedir_lista(estado)
    if not lista:
        return
    doc = leer_entero("Documento a consultar: ")
    cliente, pasos = busqueda_lineal(lista, doc)
    if not cliente:
        print(f"No encontrado ({pasos} pasos)."); return
    with repo.conectar() as conn:
        cuentas = repo.cuentas_de(conn, cliente["id"])
    mostrar_cliente(cliente, cuentas)
    print(f"  (encontrado en {pasos} pasos)")


def op_eliminar(estado):
    lista = pedir_lista(estado)
    if not lista:
        return
    doc = leer_entero("Documento del cliente a eliminar: ")
    nodo, _ = lista.buscar(doc)
    if nodo is None:
        print("No existe ese cliente."); return
    cid = nodo.cliente["id"]

    def permiso(c):
        print("Se eliminara (junto con sus cuentas y movimientos):")
        mostrar_cliente(c)
        return confirmar("¿Confirma la eliminacion?")

    resultado = lista.eliminar(doc, permiso)
    if resultado == "eliminado":
        with repo.conectar() as conn:
            repo.eliminar_cliente(conn, cid)
        print("Cliente eliminado de la lista y de la BD.")
    else:
        print("Operacion cancelada: no se elimino nada.")


def op_lineal(estado):
    lista = pedir_lista(estado)
    if not lista:
        return
    doc = leer_entero("Documento a buscar (lineal): ")
    cliente, pasos = busqueda_lineal(lista, doc)
    print("  Encontrado:" if cliente else "  No encontrado.", f"pasos = {pasos}  (n = {len(lista)})")
    if cliente:
        mostrar_cliente(cliente)


def op_binaria(estado):
    lista = pedir_lista(estado)
    if not lista:
        return
    docs = merge_sort([c["documento"] for c in lista.recorrer_adelante()])
    doc = leer_entero("Documento a buscar (binaria): ")
    idx, pasos = busqueda_binaria(docs, doc)
    print(f"  {'Encontrado en el indice ' + str(idx) if idx >= 0 else 'No encontrado'}, "
          f"pasos = {pasos}  (n = {len(docs)}, log2(n) ~ {len(docs).bit_length() - 1}..{len(docs).bit_length()})")


def op_experimento(_estado):
    print("Ejecutando experimento (puede tardar unos segundos)...")
    imprimir_experimento(experimento())


def op_merge_sort(estado):
    lista = pedir_lista(estado)
    if not lista:
        return
    clientes = lista.a_lista()
    cont = {"comparaciones": 0}
    ordenados = merge_sort(clientes, clave=clave_apellido_nombre, contador=cont)
    ruta = exportar_csv(ordenados, SALIDA / "clientes_ordenados.csv",
                        ["id", "documento", "apellido", "nombre", "telefono"])
    print(f"Merge Sort: {len(clientes)} clientes, {cont['comparaciones']} comparaciones.")
    for c in ordenados[:5]:
        print(f"  {c['apellido']}, {c['nombre']} ({c['documento']})")
    print(f"  ...\nCSV generado: {ruta}")

    with repo.conectar() as conn:
        cuentas = repo.todas_las_cuentas(conn)
    por_saldo = merge_sort(cuentas, clave=lambda k: k["saldo"])
    ruta2 = exportar_csv(por_saldo, SALIDA / "cuentas_por_saldo.csv",
                         ["numero", "tipo", "saldo", "documento", "apellido", "nombre"])
    print(f"CSV generado: {ruta2}  (cuentas ordenadas por saldo)")


def op_movimiento(estado):
    num = leer_entero("Numero de cuenta: ")
    t = ""
    while t not in ("D", "R"):
        t = leer("[D]eposito o [R]etiro: ").upper()
    monto = leer_monto("Monto: ")
    with repo.conectar() as conn:
        try:
            nuevo = repo.mover(conn, num, "DEPOSITO" if t == "D" else "RETIRO", monto)
            print(f"Operacion exitosa. Nuevo saldo: {dinero(nuevo)}")
        except ValueError as e:
            print("No se pudo realizar:", e)


def op_historial(_estado):
    num = leer_entero("Numero de cuenta: ")
    with repo.conectar() as conn:
        if repo.cuenta(conn, num) is None:
            print("La cuenta no existe."); return
        mov = repo.historial(conn, num)
    if not mov:
        print("Sin movimientos."); return
    for m in mov:
        print(f"  {m['fecha']}  {m['tipo']:<8} {dinero(m['monto']):>16}  saldo: {dinero(m['saldo_resultante'])}")


MENU = [
    ("Crear / regenerar la base de datos", op_crear_bd),
    ("Cargar clientes de la BD a la lista doble", op_cargar),
    ("Recorrer lista adelante (cabeza -> cola)", op_adelante),
    ("Recorrer lista atras (cola -> cabeza)", op_atras),
    ("Agregar cliente (BD + lista)", op_agregar),
    ("Consultar cliente y saldos", op_consultar),
    ("Eliminar cliente (con confirmacion)", op_eliminar),
    ("Busqueda lineal por documento (cuenta pasos)", op_lineal),
    ("Busqueda binaria por documento (cuenta pasos)", op_binaria),
    ("Comparacion empirica: pasos vs n vs log2(n)", op_experimento),
    ("Merge Sort + exportar CSV", op_merge_sort),
    ("[Bonus] Deposito / retiro", op_movimiento),
    ("[Bonus] Historial de movimientos", op_historial),
]


def main():
    if not repo.RUTA_BD.exists():
        print("No existe banco.db; se genera automaticamente...")
        crear_bd()
    estado = {"lista": None}
    while True:
        print("\n===== BANCO UV =====")
        for i, (texto, _) in enumerate(MENU, 1):
            print(f" {i:>2}. {texto}")
        print("  0. Salir")
        op = leer("Opcion: ")
        if op == "0":
            print("Hasta luego."); break
        if op.isdigit() and 1 <= int(op) <= len(MENU):
            MENU[int(op) - 1][1](estado)
        else:
            print("Opcion invalida.")


if __name__ == "__main__":
    main()
