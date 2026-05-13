"""
mst.py
Implementación del Árbol de Expansión Mínima (MST) mediante:
  • Algoritmo de Prim   — O(|E| log |V|)  usando min-heap
  • Algoritmo de Kruskal — O(|E| log |E|) usando Union-Find con
    unión por rango y compresión de caminos

Práctica 7 - Diseño y Análisis de Algoritmos
"""

import heapq


# ══════════════════════════════════════════════════════════
#  Union-Find (Disjoint Set Union) con optimizaciones
# ══════════════════════════════════════════════════════════

class UnionFind:
    """
    Estructura Union-Find (DSU) con:
      - Unión por rango (union by rank)
      - Compresión de caminos (path compression)

    Complejidad amortizada por operación: O(α(|V|)) ≈ O(1)
    donde α es la función inversa de Ackermann.
    """

    def __init__(self):
        self.padre = {}   # padre[v] = padre de v
        self.rango = {}   # rango[v] = altura aproximada del árbol

    def make_set(self, v):
        """
        Crea un conjunto unitario para el vértice v.

        Args:
            v: Vértice a inicializar.
        """
        if v not in self.padre:
            self.padre[v] = v
            self.rango[v] = 0

    def find(self, v):
        """
        Encuentra el representante (raíz) del conjunto que contiene v.
        Aplica compresión de caminos para aplanar el árbol.

        Args:
            v: Vértice del que se quiere el representante.

        Returns:
            El representante del conjunto de v.
        """
        if self.padre[v] != v:
            # Compresión de caminos: apuntar directamente a la raíz
            self.padre[v] = self.find(self.padre[v])
        return self.padre[v]

    def union(self, u, v):
        """
        Une los conjuntos que contienen a u y v.
        Aplica unión por rango para mantener árboles balanceados.

        Args:
            u: Primer vértice.
            v: Segundo vértice.

        Returns:
            bool: True si se unieron conjuntos distintos, False si ya estaban unidos.
        """
        raiz_u = self.find(u)
        raiz_v = self.find(v)

        if raiz_u == raiz_v:
            return False   # Ya están en el mismo conjunto → formarían ciclo

        # Unión por rango: el árbol de menor rango se convierte en hijo
        if self.rango[raiz_u] < self.rango[raiz_v]:
            raiz_u, raiz_v = raiz_v, raiz_u   # raiz_u siempre el de mayor rango

        self.padre[raiz_v] = raiz_u

        # Solo aumentar el rango si ambos tenían el mismo rango
        if self.rango[raiz_u] == self.rango[raiz_v]:
            self.rango[raiz_u] += 1

        return True

    def mismo_conjunto(self, u, v):
        """Retorna True si u y v pertenecen al mismo conjunto."""
        return self.find(u) == self.find(v)


# ══════════════════════════════════════════════════════════
#  Algoritmo de Prim
# ══════════════════════════════════════════════════════════

def prim(grafo, origen=None):
    """
    Encuentra el Árbol de Expansión Mínima usando el algoritmo de Prim
    con una cola de prioridad (min-heap).

    Idea: Mantener un conjunto MST y expandirlo siempre con la arista
    de menor peso que conecta un vértice dentro del MST con uno fuera.

    Complejidad temporal: O(|E| log |V|)
    Complejidad espacial: O(|V| + |E|)

    Args:
        grafo (Grafo): Grafo ponderado no dirigido conexo.
        origen: Vértice inicial. Si es None, se elige el primero disponible.

    Returns:
        tuple: (peso_total, lista_de_aristas)
            peso_total (int/float): Suma de pesos del MST.
            lista_de_aristas (list): Aristas como tuplas (u, v, peso).

    Raises:
        ValueError: Si el grafo está vacío o el origen no existe.
    """
    if not grafo.vertices:
        raise ValueError("El grafo está vacío.")

    if origen is None:
        origen = next(iter(grafo.vertices))

    if origen not in grafo.vertices:
        raise ValueError(f"El vértice origen '{origen}' no existe en el grafo.")

    en_mst = set()           # Vértices ya incluidos en el MST
    aristas_mst = []         # Aristas del MST resultante
    peso_total = 0

    # Min-heap: (peso, vertice_destino, vertice_origen)
    # El origen no tiene vértice padre, usamos None
    heap = [(0, origen, None)]

    while heap and len(en_mst) < grafo.num_vertices():
        peso, v, u = heapq.heappop(heap)

        if v in en_mst:
            continue   # Ya fue procesado

        en_mst.add(v)
        peso_total += peso

        # Registrar la arista (excepto la del vértice inicial)
        if u is not None:
            aristas_mst.append((u, v, peso))

        # Explorar vecinos no incluidos en el MST
        for vecino, w in grafo.obtener_vecinos(v):
            if vecino not in en_mst:
                heapq.heappush(heap, (w, vecino, v))

    # Verificar si el grafo es conexo
    if len(en_mst) < grafo.num_vertices():
        print("Advertencia: El grafo no es conexo. "
              "El MST cubre solo la componente del origen.")

    return peso_total, aristas_mst


# ══════════════════════════════════════════════════════════
#  Algoritmo de Kruskal
# ══════════════════════════════════════════════════════════

def kruskal(grafo):
    """
    Encuentra el Árbol de Expansión Mínima usando el algoritmo de Kruskal
    con Union-Find (DSU) con unión por rango y compresión de caminos.

    Idea: Ordenar todas las aristas por peso y agregarlas al MST si no
    forman un ciclo (verificado eficientemente con Union-Find).

    Complejidad temporal: O(|E| log |E|)  — dominada por el ordenamiento
    Complejidad espacial: O(|V| + |E|)

    Args:
        grafo (Grafo): Grafo ponderado no dirigido.

    Returns:
        tuple: (peso_total, lista_de_aristas)
            peso_total (int/float): Suma de pesos del MST.
            lista_de_aristas (list): Aristas como tuplas (u, v, peso)
                                     ordenadas por peso ascendente.

    Raises:
        ValueError: Si el grafo está vacío.
    """
    if not grafo.vertices:
        raise ValueError("El grafo está vacío.")

    # Inicializar Union-Find con todos los vértices
    uf = UnionFind()
    for v in grafo.vertices:
        uf.make_set(v)

    # Ordenar todas las aristas por peso (ascendente)
    aristas_ordenadas = sorted(grafo.obtener_aristas(), key=lambda e: e[2])

    aristas_mst = []
    peso_total = 0
    n = grafo.num_vertices()

    for u, v, peso in aristas_ordenadas:
        # Agregar la arista solo si no forma ciclo
        if uf.union(u, v):
            aristas_mst.append((u, v, peso))
            peso_total += peso

            # El MST de n vértices tiene exactamente n-1 aristas
            if len(aristas_mst) == n - 1:
                break

    if len(aristas_mst) < n - 1:
        print("Advertencia: El grafo no es conexo. "
              "Se obtuvo un bosque de expansión mínima.")

    return peso_total, aristas_mst


# ══════════════════════════════════════════════════════════
#  Utilidades de presentación
# ══════════════════════════════════════════════════════════

def imprimir_mst(nombre_algo, peso_total, aristas):
    """Imprime el MST de forma legible."""
    print(f"\n{'─'*50}")
    print(f"  {nombre_algo}")
    print(f"{'─'*50}")
    print(f"  Peso total del MST: {peso_total}")
    print(f"  Aristas del MST ({len(aristas)}):")
    for u, v, p in aristas:
        print(f"    {u} ─── {v}   (peso: {p})")


# ══════════════════════════════════════════════════════════
#  Programa principal — pruebas
# ══════════════════════════════════════════════════════════

if __name__ == "__main__":
    from grafo import grafo_k4, grafo_sesion42, grafo_aleatorio

    grafos = [
        ("K4 (4 vértices, completo)", grafo_k4(), 1),
        ("Sesión 4.2 (5v, 7a)", grafo_sesion42(), 1),
        ("Aleatorio (10v, 20a)", grafo_aleatorio(10, 20), 1),
    ]

    for nombre, g, origen in grafos:
        print(f"\n{'═'*55}")
        print(f"  GRAFO: {nombre}")
        print(f"  Vértices: {g.num_vertices()}, Aristas: {g.num_aristas()}")
        print(f"{'═'*55}")

        # Prim
        peso_p, aristas_p = prim(g, origen)
        imprimir_mst("PRIM", peso_p, aristas_p)

        # Kruskal
        peso_k, aristas_k = kruskal(g)
        imprimir_mst("KRUSKAL", peso_k, aristas_k)

        # Verificar que ambos obtienen el mismo peso
        assert peso_p == peso_k, (
            f"¡Error! Prim={peso_p} ≠ Kruskal={peso_k}")
        print(f"\n  ✓ Ambos algoritmos coinciden: peso MST = {peso_p}")
