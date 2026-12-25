"""Merge Sort propio (divide y venceras)

Recurrencia: T(n) = 2 T(n/2) + Theta(n)  ->  Theta(n log n) en todos los casos
"""
import csv
from pathlib import Path


def _mezclar(izq, der, clave, contador):
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if contador is not None:
            contador["comparaciones"] += 1
        if clave(izq[i]) <= clave(der[j]):   
            resultado.append(izq[i]); i += 1
        else:
            resultado.append(der[j]); j += 1
    while i < len(izq):
        resultado.append(izq[i]); i += 1
    while j < len(der):
        resultado.append(der[j]); j += 1
    return resultado

def merge_sort(datos, clave=lambda x: x, contador=None):
    """Devuelve una lista NUEVA ordenada ascendentemente por clave(elemento).
    contador: dict opcional {'comparaciones': 0} para medir pasos.
    """
    if len(datos) <= 1:
        return list(datos)
    medio = len(datos) // 2
    izq = merge_sort(datos[:medio], clave, contador)
    der = merge_sort(datos[medio:], clave, contador)
    return _mezclar(izq, der, clave, contador)


def clave_apellido_nombre(c):
    return (c["apellido"].lower(), c["nombre"].lower(), c["documento"])


def exportar_csv(filas, ruta, columnas):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=columnas, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    return ruta
