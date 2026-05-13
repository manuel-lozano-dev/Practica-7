"""
experimentos.py
Comparación experimental del rendimiento de Prim vs Kruskal
en grafos de diferentes tamaños y densidades.

Densidades evaluadas:
  - Disperso:  |E| ≈ |V|          (casi árbol)
  - Medio:     |E| ≈ |V| * log|V|
  - Denso:     |E| ≈ |V|^2 / 4

Tamaños: |V| = 100, 200, 500, 1000

Práctica 7 - Diseño y Análisis de Algoritmos
"""

import time
import math
import random
import matplotlib
matplotlib.use("Agg")   # Backend sin GUI para entornos sin display
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from grafo import Grafo
from mst import prim, kruskal


# ══════════════════════════════════════════════════════════
#  Generador de grafos aleatorios densos / medios / dispersos
# ══════════════════════════════════════════════════════════

def generar_grafo(n_vertices, n_aristas_target, semilla=None):
    """
    Genera un grafo ponderado conexo con aproximadamente n_aristas_target aristas.

    Args:
        n_vertices (int):        Número de vértices.
        n_aristas_target (int):  Número de aristas objetivo.
        semilla (int | None):    Semilla para reproducibilidad.

    Returns:
        Grafo: Grafo ponderado aleatorio conexo.
    """
    if semilla is not None:
        random.seed(semilla)

    g = Grafo(ponderado=True)
    vertices = list(range(1, n_vertices + 1))

    # Árbol generador aleatorio (garantiza conexidad)
    orden = vertices[:]
    random.shuffle(orden)
    for i in range(1, len(orden)):
        u, v = orden[i - 1], orden[i]
        g.agregar_arista(u, v, random.randint(1, 100))

    # Aristas extra
    aristas_extra = max(0, n_aristas_target - (n_vertices - 1))
    intentos = 0
    agregadas = 0
    while agregadas < aristas_extra and intentos < aristas_extra * 10:
        u = random.choice(vertices)
        v = random.choice(vertices)
        if u != v and not any(w == v for w, _ in g.adyacencia[u]):
            g.agregar_arista(u, v, random.randint(1, 100))
            agregadas += 1
        intentos += 1

    return g


def calcular_aristas(n, densidad):
    """
    Calcula el número de aristas según la densidad deseada.

    Args:
        n (int): Número de vértices.
        densidad (str): 'disperso', 'medio' o 'denso'.

    Returns:
        int: Número de aristas.
    """
    if densidad == "disperso":
        return max(n - 1, n)                   # ≈ |V|
    elif densidad == "medio":
        return max(n - 1, int(n * math.log2(n)))   # ≈ |V| log|V|
    elif densidad == "denso":
        max_posible = n * (n - 1) // 2
        target = n * n // 4                    # ≈ |V|²/4
        return min(target, max_posible)
    else:
        raise ValueError(f"Densidad desconocida: '{densidad}'")


# ══════════════════════════════════════════════════════════
#  Medición de tiempos
# ══════════════════════════════════════════════════════════

def medir_tiempo(func, *args, repeticiones=3):
    """
    Ejecuta func(*args) varias veces y retorna el tiempo promedio en segundos.

    Args:
        func: Función a medir.
        *args: Argumentos para func.
        repeticiones (int): Número de repeticiones.

    Returns:
        float: Tiempo promedio de ejecución en segundos.
    """
    tiempos = []
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        func(*args)
        tiempos.append(time.perf_counter() - t0)
    return sum(tiempos) / len(tiempos)


# ══════════════════════════════════════════════════════════
#  Experimento principal
# ══════════════════════════════════════════════════════════

def ejecutar_experimento():
    """
    Ejecuta el experimento completo de comparación Prim vs Kruskal.

    Returns:
        dict: Resultados organizados por densidad y tamaño.
    """
    tamanos = [100, 200, 500, 1000]
    densidades = ["disperso", "medio", "denso"]
    SEMILLA = 2024

    resultados = {d: {"n": [], "aristas": [], "prim": [], "kruskal": []}
                  for d in densidades}

    print(f"{'='*70}")
    print("  EXPERIMENTO: Prim vs Kruskal — diferentes densidades y tamaños")
    print(f"{'='*70}")
    print(f"  {'n':>6} | {'|E|':>8} | {'Densidad':^10} | "
          f"{'Prim (ms)':>10} | {'Kruskal (ms)':>12}")
    print(f"  {'-'*6}-+-{'-'*8}-+-{'-'*10}-+-{'-'*10}-+-{'-'*12}")

    for n in tamanos:
        for densidad in densidades:
            e = calcular_aristas(n, densidad)
            g = generar_grafo(n, e, semilla=SEMILLA)
            e_real = g.num_aristas()

            t_prim = medir_tiempo(prim, g) * 1000      # → milisegundos
            t_kruskal = medir_tiempo(kruskal, g) * 1000

            resultados[densidad]["n"].append(n)
            resultados[densidad]["aristas"].append(e_real)
            resultados[densidad]["prim"].append(t_prim)
            resultados[densidad]["kruskal"].append(t_kruskal)

            print(f"  {n:>6} | {e_real:>8} | {densidad:^10} | "
                  f"{t_prim:>10.3f} | {t_kruskal:>12.3f}")

    return resultados


# ══════════════════════════════════════════════════════════
#  Visualización de resultados
# ══════════════════════════════════════════════════════════

COLORES = {
    "disperso": ("#2196F3", "#64B5F6"),   # azul oscuro / claro
    "medio":    ("#4CAF50", "#81C784"),   # verde oscuro / claro
    "denso":    ("#F44336", "#EF9A9A"),   # rojo oscuro / claro
}

ETIQUETAS = {
    "disperso": "Disperso  |E| ≈ |V|",
    "medio":    "Medio     |E| ≈ |V| log|V|",
    "denso":    "Denso     |E| ≈ |V|²/4",
}


def graficar_resultados(resultados, guardar_como="experimentos_resultados.png"):
    """
    Genera 3 subgráficas (una por densidad) con la comparación Prim vs Kruskal.

    Args:
        resultados (dict): Resultados del experimento.
        guardar_como (str): Ruta donde guardar la imagen.
    """
    densidades = list(resultados.keys())
    fig, ejes = plt.subplots(1, 3, figsize=(16, 5), sharey=False)
    fig.suptitle("Comparación Experimental: Prim vs Kruskal\n"
                 "Tiempo de ejecución (ms) según densidad y tamaño del grafo",
                 fontsize=13, fontweight="bold", y=1.01)

    for ax, densidad in zip(ejes, densidades):
        datos = resultados[densidad]
        ns = datos["n"]
        color_prim, color_kruskal = COLORES[densidad]

        ax.plot(ns, datos["prim"], "o-", color=color_prim,
                label="Prim", linewidth=2, markersize=7)
        ax.plot(ns, datos["kruskal"], "s--", color=color_kruskal,
                label="Kruskal", linewidth=2, markersize=7)

        ax.set_title(ETIQUETAS[densidad], fontsize=10, pad=8)
        ax.set_xlabel("Número de vértices |V|", fontsize=9)
        ax.set_ylabel("Tiempo (ms)", fontsize=9)
        ax.legend(fontsize=9)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.xaxis.set_major_locator(ticker.FixedLocator(ns))
        ax.tick_params(axis="x", labelrotation=30)

    plt.tight_layout()
    plt.savefig(guardar_como, dpi=150, bbox_inches="tight")
    print(f"\n  Gráfica guardada en: {guardar_como}")
    return guardar_como


def imprimir_tabla_resumen(resultados):
    """Imprime una tabla comparativa de los resultados."""
    print(f"\n{'='*70}")
    print("  TABLA RESUMEN (tiempos en milisegundos)")
    print(f"{'='*70}")
    header = f"  {'Densidad':^10} | {'n':>6} | {'|E|':>8} | {'Prim (ms)':>10} | {'Kruskal (ms)':>12} | Ganador"
    print(header)
    print("  " + "-" * (len(header) - 2))

    for densidad, datos in resultados.items():
        for i, n in enumerate(datos["n"]):
            tp = datos["prim"][i]
            tk = datos["kruskal"][i]
            e = datos["aristas"][i]
            ganador = "Prim" if tp < tk else "Kruskal"
            print(f"  {densidad:^10} | {n:>6} | {e:>8} | "
                  f"{tp:>10.3f} | {tk:>12.3f} | {ganador}")


def analisis_teorico():
    """Imprime el análisis teórico comparativo."""
    print(f"\n{'='*70}")
    print("  ANÁLISIS TEÓRICO")
    print(f"{'='*70}")
    texto = """
  Prim    → O(|E| log |V|)  — depende del número de aristas en el heap
  Kruskal → O(|E| log |E|)  — dominado por el ordenamiento de aristas

  En grafos DISPERSOS (|E| ≈ |V|):
    • Ambos son O(|V| log |V|), pero Kruskal suele ser más rápido en
      la práctica porque el ordenamiento es pequeño.

  En grafos DENSOS (|E| ≈ |V|²):
    • Prim: O(|V|² log |V|)
    • Kruskal: O(|V|² log |V|²) = O(|V|² log |V|)
    • En este caso Prim con heap de Fibonacci sería O(|E| + |V| log |V|),
      pero con heap binario estándar Kruskal puede ser competitivo.

  Conclusión general:
    • Kruskal es preferible en grafos dispersos.
    • Prim (con heap eficiente) es preferible en grafos densos.
    • Ambos producen exactamente el mismo MST (peso mínimo garantizado).
    """
    print(texto)


# ══════════════════════════════════════════════════════════
#  Entry point
# ══════════════════════════════════════════════════════════

if __name__ == "__main__":
    resultados = ejecutar_experimento()
    imprimir_tabla_resumen(resultados)
    analisis_teorico()
    ruta_grafica = graficar_resultados(
        resultados,
        guardar_como="/home/claude/Practica7/experimentos_resultados.png"
    )
    print("\n  Experimento finalizado con éxito.")
