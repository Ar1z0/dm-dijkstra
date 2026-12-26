import random                                 # генератор случайных чисел
import networkx as nx                        # библиотека для графов
import matplotlib.pyplot as plt              # рисование картинок

DEFAULT_SEED = 104                           # сид для тетради
SEED_FILE = "saved_seed.txt"                 # файл сохранённого сида

NODES = ["s", "x1", "x2", "x3", "x4", "x5", "x6", "t"]  # 8 вершин
EDGES_COUNT = 11                             # ровно 11 дуг

# Координаты вершин слева направо
POSITIONS = {
    "s": (0, 0),                             # исток слева
    "x1": (2, 1.3),
    "x2": (2, -1.3),
    "x3": (4, 1.3),
    "x4": (4, -1.3),
    "x5": (6, 1.3),
    "x6": (6, -1.3),
    "t": (8, 0),                             # сток справа
}

LAYERS = {"s": 0, "x1": 1, "x2": 1, "x3": 2, "x4": 2, "x5": 3, "x6": 3, "t": 4}  # номера столбцов


def pick_seed():
    """Выбор сида: по умолчанию, из файла, вручную или случайный."""
    try:
        with open(SEED_FILE, "r", encoding="utf-8") as file:  # читаем файл сида
            saved = int(file.read().strip())                  # текст в число
    except (FileNotFoundError, ValueError):                   # если файла нет
        saved = None                                          # не падаем

    print("Выберите сид генерации графа:")
    print(f"1 — По умолчанию (для тетради): {DEFAULT_SEED}")
    if saved is not None:
        print(f"2 — Загрузить сохранённый из {SEED_FILE}: {saved}")
    else:
        print("2 — Загрузить сохранённый (файл ещё не создан)")
    print("3 — Ввести свой сид вручную")
    print("4 — Сгенерировать случайный сид")

    choice = input("Ваш выбор [Enter = 1]: ").strip()         # ждём выбор

    if choice == "2" and saved is not None:
        return saved                                          # берём из файла
    if choice == "3":
        seed = int(input("Введите число (seed): "))           # ввод вручную
        answer = input("Сохранить этот сид? (y/n): ").strip().lower()
        if answer in ("y", "д", "да"):
            with open(SEED_FILE, "w", encoding="utf-8") as file:
                file.write(str(seed))                         # пишем в файл
        return seed
    if choice == "4":
        seed = random.randint(1, 99999)                       # случайное число
        print(f"Случайный сид: {seed}")
        answer = input("Сохранить этот сид? (y/n): ").strip().lower()
        if answer in ("y", "д", "да"):
            with open(SEED_FILE, "w", encoding="utf-8") as file:
                file.write(str(seed))                         # пишем в файл
        return seed

    return DEFAULT_SEED                                       # по умолчанию 104


def make_graph(seed):
    """Генерирует орграф с 8 вершинами и 11 дугами (веса от 1 до 9)."""
    gen = random.Random(seed)                                 # личный генератор

    possible_edges = []                                       # возможные дуги
    for start in NODES:
        for end in NODES:
            if start == "t" or end == "s" or (start == "s" and end == "t"):
                continue                                      # запрещаем лишние дуги
            if 1 <= LAYERS[end] - LAYERS[start] <= 2:         # только вперёд (1–2 слоя)
                possible_edges.append((start, end))

    while True:                                               # пока граф не связный
        graph = nx.DiGraph()                                  # пустой орграф
        graph.add_nodes_from(NODES)                           # добавляем 8 вершин
        edges = []

        for node in NODES[1:]:                                # всем кроме истока s
            incoming = [edge for edge in possible_edges if edge[1] == node]
            chosen = gen.choice(incoming)                     # 1 случайный вход
            if chosen not in edges:
                edges.append(chosen)

        extra_edges = [edge for edge in possible_edges if edge not in edges]  # остальные дуги
        gen.shuffle(extra_edges)                              # перемешиваем
        for edge in extra_edges:
            if len(edges) == EDGES_COUNT:                     # набрали ровно 11
                break
            edges.append(edge)

        for start, end in edges:
            graph.add_edge(start, end, weight=gen.randint(1, 9))  # длина от 1 до 9

        if len(nx.descendants(graph, "s")) == len(NODES) - 1:     # все достижимы из s
            return graph


def find_shortest_paths(graph):
    """Алгоритм Дейкстры: находит кратчайшие пути из истока s во все вершины."""
    infinity = float("inf")                                   # бесконечность ∞
    distances = {node: infinity for node in NODES}            # метки l(v)
    previous = {node: None for node in NODES}                 # откуда пришли
    visited = set()                                           # обведённые вершины
    distances["s"] = 0                                        # старт l(s) = 0

    while len(visited) < len(NODES):                          # пока не все обведены
        not_visited = [node for node in NODES if node not in visited]  # ещё не обведённые
        current = min(not_visited, key=lambda node: distances[node])   # минимум среди меток
        visited.add(current)                                  # обводим кружком

        for neighbor in graph.successors(current):            # исходящие соседи Γ(current)
            edge_weight = graph[current][neighbor]["weight"]  # длина дуги
            new_distance = distances[current] + edge_weight   # l(current) + вес
            if new_distance < distances[neighbor]:            # если путь короче
                distances[neighbor] = new_distance            # обновляем метку
                previous[neighbor] = current                  # запоминаем предка

    paths = {}                                                # восстанавливаем пути
    for node in NODES:
        route = []
        step = node
        while step is not None:                               # идём задом наперёд
            route.append(step)
            step = previous[step]
        paths[node] = list(reversed(route))                   # переворачиваем путь

    return distances, paths                                   # длины и пути


def show_graph(graph, shortest_route, total_length, seed):
    """Рисует орграф и выделяет кратчайший путь от s до t."""
    route_edges = list(zip(shortest_route, shortest_route[1:]))  # пары дуг пути

    plt.figure(figsize=(10.5, 5.8))                           # размер картинки

    node_colors = []                                          # цвета вершин
    for node in NODES:
        if node == "s":
            node_colors.append("#4CAF50")                     # исток — зелёный
        elif node == "t":
            node_colors.append("#E53935")                     # сток — красный
        elif node in shortest_route:
            node_colors.append("#FFB74D")                     # путь — оранжевый
        else:
            node_colors.append("#90CAF9")                     # остальные — голубой

    nx.draw_networkx_nodes(graph, POSITIONS, nodelist=NODES, node_color=node_colors,
                           edgecolors="#263238", linewidths=1.8, node_size=1100)  # кружки
    nx.draw_networkx_labels(graph, POSITIONS, font_size=12, font_weight="bold")   # подписи

    plt.text(POSITIONS["s"][0], POSITIONS["s"][1] - 0.55, "исток", ha="center", fontsize=11, fontweight="bold")  # слово исток
    plt.text(POSITIONS["t"][0], POSITIONS["t"][1] - 0.55, "сток", ha="center", fontsize=11, fontweight="bold")   # слово сток

    for start, end in graph.edges():                          # рисуем каждую дугу
        is_shortest = (start, end) in route_edges             # дуга из ответа?
        line_color = "#D32F2F" if is_shortest else "#607D8B"  # красный или серый
        line_width = 3.5 if is_shortest else 1.8              # толщина стрелки
        is_curved = (LAYERS[end] - LAYERS[start] == 2) and (POSITIONS[start][1] == POSITIONS[end][1])  # через вершину?
        curve = (-0.28 if POSITIONS[start][1] > 0 else 0.28) if is_curved else 0.0  # изгиб дуги
        nx.draw_networkx_edges(graph, POSITIONS, edgelist=[(start, end)],
                               edge_color=line_color, width=line_width,
                               arrows=True, arrowsize=20, node_size=1100,
                               connectionstyle=f"arc3,rad={curve}")  # сама стрелка

        label_x = POSITIONS[start][0] * 0.65 + POSITIONS[end][0] * 0.35  # X подписи (35%)
        label_y = POSITIONS[start][1] * 0.65 + POSITIONS[end][1] * 0.35  # Y подписи (35%)
        if is_curved:
            label_x = (POSITIONS[start][0] + POSITIONS[end][0]) / 2      # по центру дуги
            label_y = POSITIONS[start][1] + (0.42 if POSITIONS[start][1] > 0 else -0.42)  # сдвиг от дуги
        edge_weight = graph[start][end]["weight"]
        plt.text(label_x, label_y, str(edge_weight), ha="center", va="center",
                 fontsize=11, fontweight="bold",
                 color="#B71C1C" if is_shortest else "#111111",
                 bbox=dict(boxstyle="round,pad=0.2", fc="white",
                           ec="#D32F2F" if is_shortest else "#90A4AE", lw=1))  # вес в рамке

    plt.title(f"Орграф (8 вершин, 11 рёбер), seed = {seed}\n"
              f"Кратчайший путь s → t: {' → '.join(shortest_route)} (длина = {total_length})",
              fontsize=13, fontweight="bold", pad=12)         # заголовок
    plt.ylim(-2.1, 2.2)                                       # отступы сверху/снизу
    plt.axis("off")                                           # убираем оси
    plt.tight_layout()                                        # плотная компоновка
    plt.savefig(f"graph_seed_{seed}.png", dpi=180)            # сохраняем PNG
    print(f"\nРисунок сохранён в файл graph_seed_{seed}.png")
    plt.show()                                                # показываем окно


if __name__ == "__main__":                                    # точка запуска
    seed = pick_seed()                                        # получаем сид
    graph = make_graph(seed)                                  # строим орграф

    print(f"\nИспользуемый сид: {seed}")
    print("Список дуг (начало -> конец : длина):")
    sorted_edges = sorted(graph.edges(), key=lambda edge: (NODES.index(edge[0]), NODES.index(edge[1])))
    for start, end in sorted_edges:
        print(f"  {start} -> {end} : {graph[start][end]['weight']}")  # печатаем дуги

    distances, paths = find_shortest_paths(graph)             # запускаем Дейкстру

    print("\n=== ПУНКТ 2: Кратчайшие пути из s во все остальные вершины ===")
    for node in NODES[1:]:                                    # кроме истока s
        route_text = " → ".join(paths[node])
        print(f"  s -> {node:<2} | длина = {int(distances[node]):>2} | путь: {route_text}")

    show_graph(graph, paths["t"], int(distances["t"]), seed)  # рисуем граф
