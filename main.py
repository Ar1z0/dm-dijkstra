import random                                 # генератор случайных чисел
import networkx as nx                        # библиотека для графов
import matplotlib.pyplot as plt              # рисование картинок

DEFAULT_SEED = 104                           # сид для тетради
SEED_FILE = "saved_seed.txt"                 # файл сохранённого сида

VERTICES = ["s", "x1", "x2", "x3", "x4", "x5", "x6", "t"]  # 8 вершин
NUM_EDGES = 11                               # ровно 11 дуг

# Координаты вершин слева направо
POS = {
    "s": (0, 0),                             # исток слева
    "x1": (2, 1.3),
    "x2": (2, -1.3),
    "x3": (4, 1.3),
    "x4": (4, -1.3),
    "x5": (6, 1.3),
    "x6": (6, -1.3),
    "t": (8, 0),                             # сток справа
}

LAYER = {"s": 0, "x1": 1, "x2": 1, "x3": 2, "x4": 2, "x5": 3, "x6": 3, "t": 4}  # номера столбцов


def choose_seed():
    """Выбор сида: по умолчанию, из файла, вручную или случайный."""
    try:
        with open(SEED_FILE, "r", encoding="utf-8") as f:  # читаем файл сида
            saved_seed = int(f.read().strip())             # текст в число
    except (FileNotFoundError, ValueError):                # если файла нет
        saved_seed = None                                  # не падаем

    print("Выберите сид генерации графа:")
    print(f"1 — По умолчанию (для тетради): {DEFAULT_SEED}")
    if saved_seed is not None:
        print(f"2 — Загрузить сохранённый из {SEED_FILE}: {saved_seed}")
    else:
        print("2 — Загрузить сохранённый (файл ещё не создан)")
    print("3 — Ввести свой сид вручную")
    print("4 — Сгенерировать случайный сид")

    choice = input("Ваш выбор [Enter = 1]: ").strip()      # ждём выбор

    if choice == "2" and saved_seed is not None:
        return saved_seed                                  # берём из файла
    if choice == "3":
        seed = int(input("Введите число (seed): "))        # ввод вручную
        if input("Сохранить этот сид? (y/n): ").strip().lower() in ("y", "д", "да"):
            with open(SEED_FILE, "w", encoding="utf-8") as f:
                f.write(str(seed))                         # пишем в файл
        return seed
    if choice == "4":
        seed = random.randint(1, 99999)                    # случайное число
        print(f"Случайный сид: {seed}")
        if input("Сохранить этот сид? (y/n): ").strip().lower() in ("y", "д", "да"):
            with open(SEED_FILE, "w", encoding="utf-8") as f:
                f.write(str(seed))                         # пишем в файл
        return seed

    return DEFAULT_SEED                                    # по умолчанию 104


def generate_graph(seed):
    """Генерирует орграф с 8 вершинами и 11 дугами (веса от 1 до 9)."""
    rng = random.Random(seed)                              # личный генератор

    candidates = []                                        # возможные дуги
    for u in VERTICES:
        for v in VERTICES:
            if u == "t" or v == "s" or (u == "s" and v == "t"):
                continue                                   # запрещаем лишние дуги
            if 1 <= LAYER[v] - LAYER[u] <= 2:              # только вперёд (1–2 слоя)
                candidates.append((u, v))

    while True:                                            # пока граф не связный
        G = nx.DiGraph()                                   # пустой орграф
        G.add_nodes_from(VERTICES)                         # добавляем 8 вершин
        edges = []

        for v in VERTICES[1:]:                             # всем кроме истока s
            incoming = [e for e in candidates if e[1] == v]
            e = rng.choice(incoming)                       # 1 случайный вход
            if e not in edges:
                edges.append(e)

        rest = [e for e in candidates if e not in edges]   # остальные дуги
        rng.shuffle(rest)                                  # перемешиваем
        for e in rest:
            if len(edges) == NUM_EDGES:                    # набрали ровно 11
                break
            edges.append(e)

        for u, v in edges:
            G.add_edge(u, v, weight=rng.randint(1, 9))     # длина от 1 до 9

        if len(nx.descendants(G, "s")) == len(VERTICES) - 1:  # все достижимы из s
            return G


def dijkstra(G):
    """Алгоритм Дейкстры: находит кратчайшие пути из истока s во все вершины."""
    inf = float("inf")                                     # бесконечность ∞
    dist = {v: inf for v in VERTICES}                      # метки l(v)
    parent = {v: None for v in VERTICES}                   # откуда пришли
    fixed = set()                                          # обведённые вершины
    dist["s"] = 0                                          # старт l(s) = 0

    while len(fixed) < len(VERTICES):                      # пока не все обведены
        unfixed = [v for v in VERTICES if v not in fixed]  # ещё не обведённые
        u = min(unfixed, key=lambda v: dist[v])            # минимум среди меток
        fixed.add(u)                                       # обводим u кружком

        for v in G.successors(u):                          # исходящие соседи Γ(u)
            new_dist = dist[u] + G[u][v]["weight"]         # l(u) + длина дуги
            if new_dist < dist[v]:                         # если путь короче
                dist[v] = new_dist                         # обновляем метку
                parent[v] = u                              # запоминаем предка

    paths = {}                                             # восстанавливаем пути
    for v in VERTICES:
        path = []
        cur = v
        while cur is not None:                             # идём задом наперёд
            path.append(cur)
            cur = parent[cur]
        paths[v] = list(reversed(path))                    # переворачиваем путь

    return dist, paths                                     # длины и пути


def draw_graph(G, shortest_path, shortest_dist, seed):
    """Рисует орграф и выделяет кратчайший путь от s до t."""
    path_edges = list(zip(shortest_path, shortest_path[1:]))  # пары дуг пути

    plt.figure(figsize=(10.5, 5.8))                        # размер картинки

    colors = []                                            # цвета вершин
    for v in VERTICES:
        if v == "s":
            colors.append("#4CAF50")                       # исток — зелёный
        elif v == "t":
            colors.append("#E53935")                       # сток — красный
        elif v in shortest_path:
            colors.append("#FFB74D")                       # путь — оранжевый
        else:
            colors.append("#90CAF9")                       # остальные — голубой

    nx.draw_networkx_nodes(G, POS, nodelist=VERTICES, node_color=colors,
                           edgecolors="#263238", linewidths=1.8, node_size=1100)  # кружки
    nx.draw_networkx_labels(G, POS, font_size=12, font_weight="bold")             # подписи

    plt.text(POS["s"][0], POS["s"][1] - 0.55, "исток", ha="center", fontsize=11, fontweight="bold")  # слово исток
    plt.text(POS["t"][0], POS["t"][1] - 0.55, "сток", ha="center", fontsize=11, fontweight="bold")   # слово сток

    for u, v in G.edges():                                 # рисуем каждую дугу
        is_path = (u, v) in path_edges                     # дуга из ответа?
        color = "#D32F2F" if is_path else "#607D8B"        # красный или серый
        width = 3.5 if is_path else 1.8                    # толщина стрелки
        is_skip = (LAYER[v] - LAYER[u] == 2) and (POS[u][1] == POS[v][1])  # дуга через вершину?
        rad = (-0.28 if POS[u][1] > 0 else 0.28) if is_skip else 0.0       # изгиб дуги
        nx.draw_networkx_edges(G, POS, edgelist=[(u, v)], edge_color=color, width=width,
                               arrows=True, arrowsize=20, node_size=1100,
                               connectionstyle=f"arc3,rad={rad}")          # сама стрелка

        x = POS[u][0] * 0.65 + POS[v][0] * 0.35            # X подписи (35%)
        y = POS[u][1] * 0.65 + POS[v][1] * 0.35            # Y подписи (35%)
        if is_skip:
            x = (POS[u][0] + POS[v][0]) / 2                # по центру дуги
            y = POS[u][1] + (0.42 if POS[u][1] > 0 else -0.42)  # сдвиг от дуги
        plt.text(x, y, str(G[u][v]["weight"]), ha="center", va="center",
                 fontsize=11, fontweight="bold",
                 color="#B71C1C" if is_path else "#111111",
                 bbox=dict(boxstyle="round,pad=0.2", fc="white",
                           ec="#D32F2F" if is_path else "#90A4AE", lw=1))  # вес в рамке

    plt.title(f"Орграф (8 вершин, 11 рёбер), seed = {seed}\n"
              f"Кратчайший путь s → t: {' → '.join(shortest_path)} (длина = {shortest_dist})",
              fontsize=13, fontweight="bold", pad=12)      # заголовок
    plt.ylim(-2.1, 2.2)                                    # отступы сверху/снизу
    plt.axis("off")                                        # убираем оси
    plt.tight_layout()                                     # плотная компоновка
    plt.savefig(f"graph_seed_{seed}.png", dpi=180)         # сохраняем PNG
    print(f"\nРисунок сохранён в файл graph_seed_{seed}.png")
    plt.show()                                             # показываем окно


if __name__ == "__main__":                                 # точка запуска
    seed = choose_seed()                                   # получаем сид
    G = generate_graph(seed)                               # строим орграф

    print(f"\nИспользуемый сид: {seed}")
    print("Список дуг (начало -> конец : длина):")
    for u, v in sorted(G.edges(), key=lambda e: (VERTICES.index(e[0]), VERTICES.index(e[1]))):
        print(f"  {u} -> {v} : {G[u][v]['weight']}")       # печатаем дуги

    dist, paths = dijkstra(G)                              # запускаем Дейкстру

    print("\n=== ПУНКТ 2: Кратчайшие пути из s во все остальные вершины ===")
    for v in VERTICES[1:]:                                 # кроме истока s
        print(f"  s -> {v:<2} | длина = {int(dist[v]):>2} | путь: {' → '.join(paths[v])}")

    draw_graph(G, paths["t"], int(dist["t"]), seed)        # рисуем граф
