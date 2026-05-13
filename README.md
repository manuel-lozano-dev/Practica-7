# Práctica 7 — Recorridos en Grafos y Árboles de Expansión Mínima

**Curso:** Diseño y Análisis de Algoritmos  
**Práctica:** 7  
**Profesor:** Aldana Saldaña Hector
**Alumno:** Rivera Murillo José Manuel
**Grupo:** 2507

---

## Descripción

Implementación completa de algoritmos clásicos de grafos:

| Archivo | Contenido |
|---------|-----------|
| `grafo.py` | Representación con listas de adyacencia + grafos de prueba |
| `recorridos.py` | BFS, DFS y detección de ciclos |
| `mst.py` | Prim (min-heap) y Kruskal (Union-Find) |
| `experimentos.py` | Comparación experimental Prim vs Kruskal |
| `reporte.pdf` | Informe completo en PDF |

---

## Requisitos

```bash
pip install matplotlib reportlab
```

---

## Ejecución

```bash
# Probar representación de grafos
python grafo.py

# Probar BFS, DFS y detección de ciclos
python recorridos.py

# Probar Prim y Kruskal
python mst.py

# Ejecutar experimento (genera gráfica PNG)
python experimentos.py
```

---

## Algoritmos implementados

### BFS — `bfs(grafo, origen)`
- Calcula distancias mínimas (aristas) desde el origen
- Complejidad: **O(|V| + |E|)**

### DFS — `dfs(grafo, origen)`
- Orden de visita en preorden
- Versión iterativa y recursiva
- Complejidad: **O(|V| + |E|)**

### `tiene_ciclo(grafo)`
- Detección de ciclos con DFS
- Maneja grafos disconexos
- Complejidad: **O(|V| + |E|)**

### Prim — `prim(grafo, origen)`
- Min-heap para selección de arista mínima
- Complejidad: **O(|E| log |V|)**

### Kruskal — `kruskal(grafo)`
- Union-Find con unión por rango + compresión de caminos
- Complejidad: **O(|E| log |E|)**

---

