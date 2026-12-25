"""Busqueda lineal (sobre la lista doble) y binaria (sobre arreglo ordenado)."""
import math
import random

from lista_doble import ListaDoble
from merge_sort import merge_sort


def busqueda_lineal(lista, documento):
    """O(n). Devuelve (cliente | None, pasos)."""
    nodo, pasos = lista.buscar(documento)
    return (nodo.cliente if nodo else None), pasos


def busqueda_binaria(arreglo, objetivo):
    """O(log n). El arreglo DEBE estar ordenado. Devuelve (indice | -1, pasos)."""
    izq, der = 0, len(arreglo) - 1
    pasos = 0
    while izq <= der:
        pasos += 1
        medio = (izq + der) // 2
        if arreglo[medio] == objetivo:
            return medio, pasos
        if arreglo[medio] < objetivo:
            izq = medio + 1
        else:
            der = medio - 1
    return -1, pasos


def experimento(tamanos=(100, 500, 1000, 5000, 10000, 50000), repeticiones=200, semilla=7):
    """Mide pasos reales y los compara con n, n/2 y log2(n).

    Devuelve una lista de dicts con: n, lineal_prom, lineal_peor, binaria_prom,
    binaria_peor, log2n, n_log2n y comparaciones de Merge Sort.
    """
    rnd = random.Random(semilla)
    resultados = []
    for n in tamanos:
        docs = rnd.sample(range(10_000_000, 2_000_000_000), n)
        lista = ListaDoble.desde_clientes([{"documento": d} for d in docs])
        ordenados = merge_sort(docs)

        objetivos = [rnd.choice(docs) for _ in range(repeticiones)]
        lin = [busqueda_lineal(lista, d)[1] for d in objetivos]
        bin_ = [busqueda_binaria(ordenados, d)[1] for d in objetivos]
        peor_lin = busqueda_lineal(lista, docs[-1])[1]           # ultimo nodo
        peor_bin = max(busqueda_binaria(ordenados, d)[1] for d in ordenados[:: max(1, n // 500)])

        cont = {"comparaciones": 0}
        merge_sort(docs, contador=cont)

        resultados.append({
            "n": n,
            "lineal_prom": sum(lin) / len(lin),
            "lineal_peor": peor_lin,
            "binaria_prom": sum(bin_) / len(bin_),
            "binaria_peor": peor_bin,
            "log2n": math.log2(n),
            "n_log2n": n * math.log2(n),
            "ms_comparaciones": cont["comparaciones"],
        })
    return resultados


def imprimir_experimento(res):
    print(f"{'n':>7} | {'lineal prom':>11} {'n/2':>8} {'lineal peor':>11} | "
          f"{'bin prom':>8} {'bin peor':>8} {'log2(n)':>8} | {'MS comp.':>10} {'n*log2n':>10}")
    print("-" * 104)
    for r in res:
        print(f"{r['n']:>7} | {r['lineal_prom']:>11.1f} {r['n'] / 2:>8.1f} {r['lineal_peor']:>11} | "
              f"{r['binaria_prom']:>8.2f} {r['binaria_peor']:>8} {r['log2n']:>8.2f} | "
              f"{r['ms_comparaciones']:>10} {r['n_log2n']:>10.0f}")
