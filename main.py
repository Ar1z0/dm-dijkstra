import random
import networkx as nx
import matplotlib.pyplot as plt

# Предустановленный сид по умолчанию (нужен для проверки работы в тетради)
DEFAULT_SEED = 104
SEED_FILE = "saved_seed.txt"

# 8 вершин: исток s, 6 промежуточных (x1..x6), сток t
VERTICES = ["s", "x1", "x2", "x3", "x4", "x5", "x6", "t"]
NUM_EDGES = 11

# Координаты вершин для красивого рисунка слева направо
POS = {
    "s": (0, 0),
    "x1": (2, 1.3),
    "x2": (2, -1.3),
    "x3": (4, 1.3),
    "x4": (4, -1.3),
    "x5": (6, 1.3),
    "x6": (6, -1.3),
    "t": (8, 0),
}

# Номер слоя каждой вершины (дуги идут слева направо, без петель)
LAYER = {"s": 0, "x1": 1, "x2": 1, "x3": 2, "x4": 2, "x5": 3, "x6": 3, "t": 4}


def choose_seed():
    """Выбор сида: по умолчанию, из файла, вручную или случайный."""
    # Пробуем прочитать сохранённый сид из файла
    try:
        with open(SEED_FILE, "r", encoding="utf-8") as f:
            saved_seed = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        saved_seed = None

    print("Выберите сид генерации графа:")
    print(f"1 — По умолчанию (для тетради): {DEFAULT_SEED}")
    if saved_seed is not None:
        print(f"2 — Загрузить сохранённый из {SEED_FILE}: {saved_seed}")
    else:
        print("2 — Загрузить сохранённый (файл ещё не создан)")
    print("3 — Ввести свой сид вручную")
    print("4 — Сгенерировать случайный сид")

    choice = input("Ваш выбор [Enter = 1]: ").strip()

    if choice == "2" and saved_seed is not None:
        return saved_seed
    if choice == "3":
        seed = int(input("Введите число (seed): "))
        if input("Сохранить этот сид? (y/n): ").strip().lower() in ("y", "д", "да"):
            with open(SEED_FILE, "w", encoding="utf-8") as f:
                f.write(str(seed))
        return seed
    if choice == "4":
        seed = random.randint(1, 99999)
        print(f"Случайный сид: {seed}")
        if input("Сохранить этот сид? (y/n): ").strip().lower() in ("y", "д", "да"):
            with open(SEED_FILE, "w", encoding="utf-8") as f:
                f.write(str(seed))
        return seed

    return DEFAULT_SEED


def generate_graph(seed):
    """Генерирует орграф с 8 вершинами и 11 дугами (веса от 1 до 9)."""
    rng = random.Random(seed)

    # Собираем все допустимые дуги слева направо (без s -> t напрямую)
    candidates = []
    for u in VERTICES:
        for v in VERTICES:
            if u == "t" or v == "s" or (u == "s" and v == "t"):
                continue
            if 1 <= LAYER[v] - LAYER[u] <= 2:
                candidates.append((u, v))

    while True:
        G = nx.DiGraph()
        G.add_nodes_from(VERTICES)
        edges = []

        # Гарантируем, что в каждую вершину (кроме истока) входит хотя бы 1 дуга
        for v in VERTICES[1:]:
            incoming = [e for e in candidates if e[1] == v]
            e = rng.choice(incoming)
            if e not in edges:
                edges.append(e)

        # Добираем случайные дуги до 11 штук
        rest = [e for e in candidates if e not in edges]
        rng.shuffle(rest)
        for e in rest:
            if len(edges) == NUM_EDGES:
                break
            edges.append(e)

        # Добавляем дуги со случайными длинами от 1 до 9
        for u, v in edges:
            G.add_edge(u, v, weight=rng.randint(1, 9))

        # Проверяем, что из истока s достижимы все остальные вершины
        if len(nx.descendants(G, "s")) == len(VERTICES) - 1:
            return G


def dijkstra(G):
    """Алгоритм Дейкстры: находит кратчайшие пути из истока s во все вершины."""
    inf = float("inf")
    dist = {v: inf for v in VERTICES}    # кратчайшее расстояние от s до каждой вершины
    parent = {v: None for v in VERTICES}  # предыдущая вершина на кратчайшем пути
    fixed = set()                         # уже обработанные вершины
    dist["s"] = 0

    while len(fixed) < len(VERTICES):
        # Выбираем необработанную вершину с минимальной меткой
        unfixed = [v for v in VERTICES if v not in fixed]
        u = min(unfixed, key=lambda v: dist[v])
        fixed.add(u)

        # Пробуем улучшить расстояния до её соседей
        for v in G.successors(u):
            new_dist = dist[u] + G[u][v]["weight"]
            if new_dist < dist[v]:
                dist[v] = new_dist
                parent[v] = u

    # Восстанавливаем кратчайший путь для каждой вершины
    paths = {}
    for v in VERTICES:
        path = []
        cur = v
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        paths[v] = list(reversed(path))

    return dist, paths


def draw_graph(G, shortest_path, shortest_dist, seed):
    """Рисует орграф и выделяет кратчайший путь от s до t."""
    path_edges = list(zip(shortest_path, shortest_path[1:]))

    plt.figure(figsize=(10.5, 5.8))

    # Цвета вершин
    colors = []
    for v in VERTICES:
        if v == "s":
            colors.append("#4CAF50")
        elif v == "t":
            colors.append("#E53935")
        elif v in shortest_path:
            colors.append("#FFB74D")
        else:
            colors.append("#90CAF9")

    # Рисуем вершины и подписи s, x1..x6, t
    nx.draw_networkx_nodes(G, POS, nodelist=VERTICES, node_color=colors,
                           edgecolors="#263238", linewidths=1.8, node_size=1100)
    nx.draw_networkx_labels(G, POS, font_size=12, font_weight="bold")

    # Подписи "исток" и "сток" под крайними вершинами
    plt.text(POS["s"][0], POS["s"][1] - 0.55, "исток", ha="center", fontsize=11, fontweight="bold")
    plt.text(POS["t"][0], POS["t"][1] - 0.55, "сток", ha="center", fontsize=11, fontweight="bold")

    # Рисуем дуги по одной, чтобы длинные дуги (через вершину) красиво огибали её
    for u, v in G.edges():
        is_path = (u, v) in path_edges
        color = "#D32F2F" if is_path else "#607D8B"
        width = 3.5 if is_path else 1.8
        # Если дуга идёт горизонтально через слой (например x1 -> x5), изгибаем её
        is_skip = (LAYER[v] - LAYER[u] == 2) and (POS[u][1] == POS[v][1])
        rad = (-0.28 if POS[u][1] > 0 else 0.28) if is_skip else 0.0
        nx.draw_networkx_edges(G, POS, edgelist=[(u, v)], edge_color=color, width=width,
                               arrows=True, arrowsize=20, node_size=1100,
                               connectionstyle=f"arc3,rad={rad}")

        # Подпись длины дуги (чуть ближе к началу дуги, чтобы не попадала на перекрестие)
        x = POS[u][0] * 0.65 + POS[v][0] * 0.35
        y = POS[u][1] * 0.65 + POS[v][1] * 0.35
        if is_skip:
            x = (POS[u][0] + POS[v][0]) / 2
            y = POS[u][1] + (0.42 if POS[u][1] > 0 else -0.42)
        plt.text(x, y, str(G[u][v]["weight"]), ha="center", va="center",
                 fontsize=11, fontweight="bold",
                 color="#B71C1C" if is_path else "#111111",
                 bbox=dict(boxstyle="round,pad=0.2", fc="white",
                           ec="#D32F2F" if is_path else "#90A4AE", lw=1))

    plt.title(f"Орграф (8 вершин, 11 рёбер), seed = {seed}\n"
              f"Кратчайший путь s → t: {' → '.join(shortest_path)} (длина = {shortest_dist})",
              fontsize=13, fontweight="bold", pad=12)
    plt.ylim(-2.1, 2.2)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(f"graph_seed_{seed}.png", dpi=180)
    print(f"\nРисунок сохранён в файл graph_seed_{seed}.png")
    plt.show()


if __name__ == "__main__":
    seed = choose_seed()
    G = generate_graph(seed)

    print(f"\nИспользуемый сид: {seed}")
    print("Список дуг (начало -> конец : длина):")
    for u, v in sorted(G.edges(), key=lambda e: (VERTICES.index(e[0]), VERTICES.index(e[1]))):
        print(f"  {u} -> {v} : {G[u][v]['weight']}")

    dist, paths = dijkstra(G)

    print("\n=== ПУНКТ 2: Кратчайшие пути из s во все остальные вершины ===")
    for v in VERTICES[1:]:
        print(f"  s -> {v:<2} | длина = {int(dist[v]):>2} | путь: {' → '.join(paths[v])}")

    draw_graph(G, paths["t"], int(dist["t"]), seed)
