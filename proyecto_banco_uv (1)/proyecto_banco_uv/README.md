 Banco UV — Proyecto Final ADA (Universidad del Valle)#

Banco con SQLite, una lista doblemente enlazada de clientes,
busqueda lineal y binaria (con conteo de pasos) y Merge Sort propio con exportacion a CSV.

Integrante: James Rojas — Codigo 2561287

# Requisitos
- Python 3.8 o superior: solo usa la biblioteca estandar (sqlite3, csv, random, math).

# Ejecucion

# Windows (CMD o PowerShell)
cd proyecto_banco_uv
python db\crear_bd.py
python main.py

# macOS / Linux (Terminal)
cd proyecto_banco_uv
python3 db/crear_bd.py
python3 main.py

- crear_bd.py borra y recrea db/banco.db con 60 clientes y ~83 cuentas (AHORROS/CORRIENTE) Acepta un argumento opcional: python db/crear_bd.py 100.
- Si banco.db no existe, main.py lo genera solo. Tambien se puede regenerar desde el menu (opcion 1).
- Flujo recomendado en el menu: 2 (cargar lista)  3/4 (recorridos)  6 (consultar)  8/9/10 (busquedas) → 11 (Merge Sort + CSV).

# Menu
| Opcion | Funcion |
| 1 | Crear/regenerar la BD |
| 2 | Cargar clientes de la BD a la lista doble |
| 3 / 4 | Recorrer adelante / atras |
| 5 | Agregar cliente + cuenta (BD y lista) |
| 6 | Consultar cliente y saldos de sus cuentas |
| 7 | Eliminar cliente (pide s/n; solo s elimina) |
| 8 | Busqueda lineal por documento (muestra pasos) |
| 9 | Busqueda binaria por documento (muestra pasos) |
| 10 | Comparacion empirica pasos vs n vs log₂(n) |
| 11 | Merge Sort → salida/clientes_ordenados.csv y salida/cuentas_por_saldo.csv |
| 12 / 13 | Bonus: deposito/retiro e historial de movimientos |

# Estructura

proyecto_banco_uv/
  README.md
  main.py            # menu principal
  repositorio.py     # acceso a SQLite
  lista_doble.py     # Nodo y ListaDoble
  busquedas.py       # lineal, binaria
  merge_sort.py      # Merge Sort propio + exportacion CSV
  db/crear_bd.py     # genera banco.db
  sql/esquema.sql    # esquema (clientes, cuentas, movimientos)
  salida/            # CSV generados
  informe.docx       # informe de analisis


# Notas
- merge_sort.py no usa sorted() ni list.sort()
