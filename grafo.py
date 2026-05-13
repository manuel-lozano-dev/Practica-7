"""
grafo.py
Representación de grafos mediante listas de adyacencia.
Soporta grafos no dirigidos ponderados y no ponderados.

Práctica 7 - Diseño y Análisis de Algoritmos
"""


class Grafo:
    """
    Grafo no dirigido representado con listas de adyacencia.

    Atributos:
        vertices (set): Conjunto de vértices del grafo.
        adyacencia (dict): Diccionario {vertice: [(vecino, peso), ...]}.
        ponderado (bool): True si el grafo tiene pesos en las aristas.
    """

    def __init__(self, ponderado=False):
        """
        Inicializa un grafo vacío.

        Args:
            ponderado (bool): True si el grafo es ponderado. Default: False.
        """
        self.vertices = set()
        self.adyacencia = {}
        self.ponderado = ponderado

    def agregar_vertice(self, v):
        """
        Agrega un vértice al grafo.

        Args:
            v: Identificador del vértice.
        """
        if v not in self.adyacencia:
            self.vertices.add(v)
            self.adyacencia[v] = []

    def agregar_arista(self, u, v, peso=1):
        """
        Agrega una arista no dirigida entre u y v.

        Args:
            u: Vértice origen.
            v: Vértice destino.
            peso (int/float): Peso de la arista. Default: 1.
        """
        self.agregar_vertice(u)
        self.agregar_vertice(v)

        # Evitar aristas duplicadas
        if not any(vecino == v for vecino, _ in self.adyacencia[u]):
            self.adyacencia[u].append((v, peso))
        if not any(vecino == u for vecino, _ in self.adyacencia[v]):
            self.adyacencia[v].append((u, peso))

    def obtener_vecinos(self, v):
        """
        Retorna la lista de vecinos de v como tuplas (vecino, peso).

        Args:
            v: Vértice del que se quieren los vecinos.

        Returns:
            list: Lista de tuplas (vecino, peso).
        """
        return self.adyacencia.get(v, [])

    def obtener_aristas(self):
        """
        Retorna todas las aristas del grafo sin duplicados.

        Returns:
            list: Lista de tuplas (u, v, peso).
        """
        aristas = set()
        for u in self.adyacencia:
            for v, peso in self.adyacencia[u]:
                arista = (min(u, v), max(u, v), peso)
                aristas.add(arista)
        return list(aristas)

    def num_vertices(self):
        """Retorna el número de vértices."""
        return len(self.vertices)

    def num_aristas(self):
        """Retorna el número de aristas."""
        return len(self.obtener_aristas())

    def __repr__(self):
        lineas = [f"Grafo({'ponderado' if self.ponderado else 'no ponderado'})"]
        for v in sorted(self.adyacencia):
            vecinos = ", ".join(
                f"{u}(w={p})" if self.ponderado else str(u)
                for u, p in self.adyacencia[v]
            )
            lineas.append(f"  {v} -> [{vecinos}]")
        return "\n".join(lineas)


# ─────────────────────────── Grafos de prueba ───────────────────────────────

def grafo_lineal():
    """Grafo lineal: 1-2-3-4-5 (no ponderado)."""
    g = Grafo(ponderado=False)
    for u, v in [(1, 2), (2, 3), (3, 4), (4, 5)]:
        g.agregar_arista(u, v)
    return g


def grafo_con_ciclo():
    """Ciclo de 4 vértices: 1-2-3-4-1 (no ponderado)."""
    g = Grafo(ponderado=False)
    for u, v in [(1, 2), (2, 3), (3, 4), (4, 1)]:
        g.agregar_arista(u, v)
    return g


def grafo_metro():
    """
    Grafo de 6 vértices inspirado en estaciones del metro (no ponderado).
    Estaciones: A=Observatorio, B=Tacubaya, C=Balderas,
                D=Salto del Agua, E=Pino Suárez, F=Zócalo
    """
    g = Grafo(ponderado=False)
    aristas = [
        ("A", "B"), ("B", "C"), ("C", "D"),
        ("D", "E"), ("E", "F"), ("B", "D"), ("C", "F"),
    ]
    for u, v in aristas:
        g.agregar_arista(u, v)
    return g


def grafo_k4():
    """Grafo completo K4 con pesos pequeños."""
    g = Grafo(ponderado=True)
    aristas = [
        (1, 2, 1), (1, 3, 4), (1, 4, 3),
        (2, 3, 2), (2, 4, 5),
        (3, 4, 1),
    ]
    for u, v, p in aristas:
        g.agregar_arista(u, v, p)
    return g


def grafo_sesion42():
    """Grafo de 5 vértices y 7 aristas de la sesión 4.2."""
    g = Grafo(ponderado=True)
    aristas = [
        (1, 2, 2), (1, 3, 3), (1, 4, 6),
        (2, 3, 4), (2, 5, 5),
        (3, 4, 1), (3, 5, 7),
    ]
    for u, v, p in aristas:
        g.agregar_arista(u, v, p)
    return g


def grafo_aleatorio(n_vertices=10, n_aristas=20, peso_max=20, semilla=42):
    """
    Genera un grafo ponderado conexo aleatorio.

    Args:
        n_vertices (int): Número de vértices.
        n_aristas (int): Número de aristas adicionales (después de arbol).
        peso_max (int): Peso máximo de las aristas.
        semilla (int): Semilla para reproducibilidad.

    Returns:
        Grafo: Grafo ponderado aleatorio.
    """
    import random
    random.seed(semilla)

    g = Grafo(ponderado=True)
    vertices = list(range(1, n_vertices + 1))

    # Primero, crear un árbol generador para garantizar conexidad
    random.shuffle(vertices)
    for i in range(1, len(vertices)):
        u = vertices[i - 1]
        v = vertices[i]
        peso = random.randint(1, peso_max)
        g.agregar_arista(u, v, peso)

    # Agregar aristas adicionales aleatorias
    intentos = 0
    aristas_extra = 0
    target = n_aristas - (n_vertices - 1)
    while aristas_extra < target and intentos < 1000:
        u = random.choice(vertices)
        v = random.choice(vertices)
        if u != v and not any(vecino == v for vecino, _ in g.adyacencia[u]):
            peso = random.randint(1, peso_max)
            g.agregar_arista(u, v, peso)
            aristas_extra += 1
        intentos += 1

    return g


if __name__ == "__main__":
    print("=== Grafo Lineal ===")
    print(grafo_lineal())
    print()
    print("=== Grafo con Ciclo ===")
    print(grafo_con_ciclo())
    print()
    print("=== Grafo Metro ===")
    print(grafo_metro())
    print()
    print("=== K4 (ponderado) ===")
    print(grafo_k4())
    print()
    print("=== Sesión 4.2 (ponderado) ===")
    print(grafo_sesion42())
    print()
    print("=== Aleatorio 10v/20a ===")
    g = grafo_aleatorio()
    print(g)
    print(f"  Vértices: {g.num_vertices()}, Aristas: {g.num_aristas()}")
