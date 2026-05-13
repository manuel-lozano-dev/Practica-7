"""
recorridos.py
Implementación de BFS, DFS y detección de ciclos sobre grafos
representados con listas de adyacencia.

Complejidad temporal de ambos algoritmos: O(|V| + |E|)
Complejidad espacial: O(|V|)

Práctica 7 - Diseño y Análisis de Algoritmos
"""

from collections import deque


# ══════════════════════════════════════════════════════════
#  BFS — Breadth-First Search
# ══════════════════════════════════════════════════════════

def bfs(grafo, origen):
    """
    Recorrido BFS desde un vértice origen.
    Calcula la distancia mínima (en número de aristas) desde el origen
    a todos los vértices alcanzables del grafo no ponderado.

    Complejidad temporal: O(|V| + |E|)
    Complejidad espacial: O(|V|)

    Args:
        grafo (Grafo): Grafo no dirigido (ponderado o no).
        origen: Vértice de inicio del recorrido.

    Returns:
        dict: {vertice: distancia} donde distancia == -1 si no es alcanzable.
    """
    # Inicializar distancias: -1 = no visitado / no alcanzable
    distancias = {v: -1 for v in grafo.vertices}
    distancias[origen] = 0

    cola = deque([origen])

    while cola:
        actual = cola.popleft()
        for vecino, _ in grafo.obtener_vecinos(actual):
            if distancias[vecino] == -1:          # No visitado
                distancias[vecino] = distancias[actual] + 1
                cola.append(vecino)

    return distancias


def bfs_orden_visita(grafo, origen):
    """
    Retorna el orden en que BFS visita los vértices.

    Args:
        grafo (Grafo): Grafo no dirigido.
        origen: Vértice de inicio.

    Returns:
        list: Vértices en orden de visita BFS.
    """
    visitados = set()
    orden = []
    cola = deque([origen])
    visitados.add(origen)

    while cola:
        actual = cola.popleft()
        orden.append(actual)
        for vecino, _ in grafo.obtener_vecinos(actual):
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(vecino)

    return orden


# ══════════════════════════════════════════════════════════
#  DFS — Depth-First Search
# ══════════════════════════════════════════════════════════

def dfs(grafo, origen):
    """
    Recorrido DFS desde un vértice origen (versión iterativa).
    Retorna el orden de visita en preorden (orden de descubrimiento).

    Complejidad temporal: O(|V| + |E|)
    Complejidad espacial: O(|V|)

    Args:
        grafo (Grafo): Grafo no dirigido.
        origen: Vértice de inicio del recorrido.

    Returns:
        list: Vértices en orden de visita DFS (preorden).
    """
    visitados = set()
    orden = []
    pila = [origen]

    while pila:
        actual = pila.pop()
        if actual not in visitados:
            visitados.add(actual)
            orden.append(actual)
            # Agregar vecinos en orden inverso para mantener
            # el mismo orden que la versión recursiva
            vecinos = [v for v, _ in grafo.obtener_vecinos(actual)]
            for vecino in reversed(vecinos):
                if vecino not in visitados:
                    pila.append(vecino)

    return orden


def dfs_recursivo(grafo, origen):
    """
    Recorrido DFS recursivo.
    Útil para clasificación de aristas y detección de ciclos.

    Args:
        grafo (Grafo): Grafo no dirigido.
        origen: Vértice de inicio.

    Returns:
        list: Vértices en preorden DFS.
    """
    visitados = set()
    orden = []

    def _dfs(v):
        visitados.add(v)
        orden.append(v)
        for vecino, _ in grafo.obtener_vecinos(v):
            if vecino not in visitados:
                _dfs(vecino)

    _dfs(origen)
    return orden


def dfs_completo(grafo):
    """
    DFS sobre todos los vértices del grafo (maneja grafos disconexos).

    Args:
        grafo (Grafo): Grafo no dirigido.

    Returns:
        list: Todos los vértices en preorden DFS, recorriendo
              componentes desconectadas.
    """
    visitados = set()
    orden_global = []

    for v in sorted(grafo.vertices):
        if v not in visitados:
            orden_comp = dfs(grafo, v)
            for u in orden_comp:
                if u not in visitados:
                    visitados.add(u)
                    orden_global.append(u)

    return orden_global


# ══════════════════════════════════════════════════════════
#  Detección de ciclos
# ══════════════════════════════════════════════════════════

def tiene_ciclo(grafo):
    """
    Detecta si el grafo no dirigido contiene al menos un ciclo.
    Utiliza DFS: si se encuentra un vecino ya visitado que NO es
    el padre del vértice actual, existe un ciclo.

    Complejidad temporal: O(|V| + |E|)
    Complejidad espacial: O(|V|)

    Args:
        grafo (Grafo): Grafo no dirigido.

    Returns:
        bool: True si el grafo tiene ciclo, False en caso contrario.
    """
    visitados = set()

    def _dfs_ciclo(v, padre):
        """DFS auxiliar que retorna True si detecta un ciclo."""
        visitados.add(v)
        for vecino, _ in grafo.obtener_vecinos(v):
            if vecino not in visitados:
                if _dfs_ciclo(vecino, v):
                    return True
            elif vecino != padre:
                # Arista de retroceso: ciclo detectado
                return True
        return False

    # Verificar cada componente conexa
    for v in grafo.vertices:
        if v not in visitados:
            if _dfs_ciclo(v, None):
                return True

    return False


def encontrar_ciclo(grafo):
    """
    Si existe un ciclo, retorna los vértices que lo forman.

    Args:
        grafo (Grafo): Grafo no dirigido.

    Returns:
        list | None: Lista con los vértices del ciclo, o None si no hay ciclo.
    """
    visitados = {}   # {vertice: padre}
    ciclo = []

    def _dfs(v, padre):
        visitados[v] = padre
        for vecino, _ in grafo.obtener_vecinos(v):
            if vecino not in visitados:
                if _dfs(vecino, v):
                    return True
            elif vecino != padre:
                # Reconstruir el ciclo
                ciclo.append(vecino)
                actual = v
                while actual != vecino:
                    ciclo.append(actual)
                    actual = visitados[actual]
                ciclo.append(vecino)
                return True
        return False

    for v in grafo.vertices:
        if v not in visitados:
            if _dfs(v, None):
                return ciclo[::-1]

    return None


# ══════════════════════════════════════════════════════════
#  Programa principal — pruebas
# ══════════════════════════════════════════════════════════

if __name__ == "__main__":
    from grafo import grafo_lineal, grafo_con_ciclo, grafo_metro

    separador = "─" * 55

    # ── Grafo lineal ──────────────────────────────────────
    print(separador)
    print("GRAFO LINEAL: 1─2─3─4─5")
    print(separador)
    g = grafo_lineal()

    dist = bfs(g, 1)
    print("BFS distancias desde vértice 1:")
    for v in sorted(dist):
        d = dist[v]
        print(f"  1 → {v}: {d if d != -1 else '∞ (inalcanzable)'}")

    print("\nDFS orden de visita desde vértice 1:")
    print(" →".join(str(v) for v in dfs(g, 1)))

    print(f"\n¿Tiene ciclo? {tiene_ciclo(g)}")

    # ── Grafo con ciclo ──────────────────────────────────
    print()
    print(separador)
    print("GRAFO CON CICLO: 1─2─3─4─1")
    print(separador)
    g2 = grafo_con_ciclo()

    dist2 = bfs(g2, 1)
    print("BFS distancias desde vértice 1:")
    for v in sorted(dist2):
        d = dist2[v]
        print(f"  1 → {v}: {d if d != -1 else '∞ (inalcanzable)'}")

    print("\nDFS orden de visita desde vértice 1:")
    print(" →".join(str(v) for v in dfs(g2, 1)))

    print(f"\n¿Tiene ciclo? {tiene_ciclo(g2)}")
    ciclo = encontrar_ciclo(g2)
    if ciclo:
        print(f"Ciclo encontrado: {' → '.join(str(v) for v in ciclo)}")

    # ── Grafo Metro ───────────────────────────────────────
    print()
    print(separador)
    print("GRAFO METRO (6 vértices)")
    print(separador)
    g3 = grafo_metro()

    dist3 = bfs(g3, "A")
    print("BFS distancias desde A (Observatorio):")
    for v in sorted(dist3):
        d = dist3[v]
        print(f"  A → {v}: {d if d != -1 else '∞ (inalcanzable)'}")

    print("\nDFS orden de visita desde A:")
    print(" →".join(str(v) for v in dfs(g3, "A")))

    print(f"\n¿Tiene ciclo? {tiene_ciclo(g3)}")
