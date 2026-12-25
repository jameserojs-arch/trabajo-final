"""Lista doblemente enlazada de clientes (cada cliente es un dict)."""


class Nodo:
    __slots__ = ("cliente", "anterior", "siguiente")

    def __init__(self, cliente):
        self.cliente = cliente
        self.anterior = None
        self.siguiente = None


class ListaDoble:
    def __init__(self):
        self.cabeza = None
        self.cola = None
        self.tamano = 0

    # insercion 
    def insertar_final(self, cliente):
        """O(1): se usa el puntero a la cola."""
        nodo = Nodo(cliente)
        if self.cola is None:
            self.cabeza = self.cola = nodo
        else:
            nodo.anterior = self.cola
            self.cola.siguiente = nodo
            self.cola = nodo
        self.tamano += 1
        return nodo

    def insertar_inicio(self, cliente):
        """O(1)."""
        nodo = Nodo(cliente)
        if self.cabeza is None:
            self.cabeza = self.cola = nodo
        else:
            nodo.siguiente = self.cabeza
            self.cabeza.anterior = nodo
            self.cabeza = nodo
        self.tamano += 1
        return nodo

    #  recorridos: Theta(n)
    def recorrer_adelante(self):
        """Generador cabeza -> cola."""
        actual = self.cabeza
        while actual is not None:
            yield actual.cliente
            actual = actual.siguiente

    def recorrer_atras(self):
        """Generador cola -> cabeza."""
        actual = self.cola
        while actual is not None:
            yield actual.cliente
            actual = actual.anterior

    #busqueda lineal por documento: O(n) 
    def buscar(self, documento):
        """Devuelve (nodo | None, pasos). Un 'paso' = un nodo comparado."""
        pasos = 0
        actual = self.cabeza
        while actual is not None:
            pasos += 1
            if actual.cliente["documento"] == documento:
                return actual, pasos
            actual = actual.siguiente
        return None, pasos

    # eliminacion 
    def eliminar_nodo(self, nodo):
        """O(1) una vez se tiene el nodo (gracias al enlace 'anterior')."""
        if nodo.anterior is None:
            self.cabeza = nodo.siguiente
        else:
            nodo.anterior.siguiente = nodo.siguiente
        if nodo.siguiente is None:
            self.cola = nodo.anterior
        else:
            nodo.siguiente.anterior = nodo.anterior
        nodo.anterior = nodo.siguiente = None
        self.tamano -= 1

    def eliminar(self, documento, permiso):
        """Elimina el cliente con ese documento SOLO si permiso() devuelve True.

        Retorna 'no_existe', 'cancelado' o 'eliminado'.
        """
        nodo, _ = self.buscar(documento)
        if nodo is None:
            return "no_existe"
        if not permiso(nodo.cliente):
            return "cancelado"
        self.eliminar_nodo(nodo)
        return "eliminado"

    def a_lista(self):
        return list(self.recorrer_adelante())

    def __len__(self):
        return self.tamano

    @classmethod
    def desde_clientes(cls, clientes):
        lista = cls()
        for c in clientes:
            lista.insertar_final(c)
        return lista
