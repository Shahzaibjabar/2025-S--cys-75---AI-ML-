import csv, heapq, math, itertools, os
from collections import deque
import matplotlib.pyplot as plt

INF = float("inf")
needed = ["lab05_task1_attack_graph.csv", "lab05_task2_network_times.csv",
          "lab05_task2_device_names.csv", "lab05_task3_pakistan_roads.csv",
          "lab05_task3_city_coordinates.csv"]
missing = [f for f in needed if not os.path.exists(f)]
if missing:
    try:
        from google.colab import files
    except ImportError:
        raise FileNotFoundError(f"Put these files next to the script first: {missing}")
    print("Please upload the 5 CSV files of Lab 05:")
    files.upload()

def read_rows(filename):
    with open(filename, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def show_table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
    line = " | ".join(h.ljust(w) for h, w in zip(headers, widths))
    print(line)
    print("-+-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(c.ljust(w) for c, w in zip(r, widths)))

def copy_graph(g):
    return {n: dict(nb) for n, nb in g.items()}

def remove_node(g, x):
    return {n: {m: w for m, w in nb.items() if m != x} for n, nb in g.items() if n != x}

def remove_edge(g, a, b, both_ways=False):
    h = copy_graph(g)
    h[a].pop(b, None)
    if both_ways:
        h[b].pop(a, None)
    return h

def get_path(parent, target):
    if target not in parent:
        return None
    path = []
    while target is not None:
        path.append(target)
        target = parent[target]
    return path[::-1]

def path_cost(g, path):
    return sum(g[a][b] for a, b in zip(path, path[1:]))

def dijkstra_all(graph, start, order=None, updates=None):
    dist = {start: 0}
    parent = {start: None}
    counter = itertools.count()
    queue = [(0, next(counter), start)]
    visited = set()
    while queue:
        cost, _, node = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)
        if order is not None:
            order.append(node)
        for nb, w in graph[node].items():
            if nb in visited:
                continue
            new_cost = cost + w
            if new_cost < dist.get(nb, INF):
                dist[nb] = new_cost
                parent[nb] = node
                heapq.heappush(queue, (new_cost, next(counter), nb))
                if updates is not None:
                    updates.setdefault(node, []).append((nb, new_cost))
    return dist, parent

def bfs_path(graph, start, goal):
    queue = deque([[start]])
    seen = {start}
    while queue:
        path = queue.popleft()
        if path[-1] == goal:
            return path
        for nb in graph[path[-1]]:
            if nb not in seen:
                seen.add(nb)
                queue.append(path + [nb])
    return None

def bfs_hops(graph, start):
    hops = {start: 0}
    queue = deque([start])
    while queue:
        n = queue.popleft()
        for nb in graph[n]:
            if nb not in hops:
                hops[nb] = hops[n] + 1
                queue.append(nb)
    return hops
print("Setup done.")


rows1 = read_rows("lab05_task1_attack_graph.csv")
attack = {}
technique = {}
for r in rows1:
    a, b, w = r["from"].strip(), r["to"].strip(), int(r["effort_hours"])
    attack.setdefault(a, {})[b] = w
    attack.setdefault(b, {})
    technique[(a, b)] = r["technique"].strip()
print("Number of systems:", len(attack))
print("Number of moves  :", sum(len(v) for v in attack.values()))
START, DB, DC, LOG = "Internet", "Database-Server", "Domain-Controller", "Log-Server"

order1 = []
dist1, parent1 = dijkstra_all(attack, START, order=order1)
rows = []
for s in order1:
    rows.append([s, dist1[s], " -> ".join(get_path(parent1, s))])
print(f"Systems reached from {START}: {len(order1)}\n")
show_table(["System", "Minimum effort (hours)", "Path"], rows)

for target in [DB, DC, LOG]:
    p = get_path(parent1, target)
    print(f"Target: {target}")
    print("  Path        :", " -> ".join(p))
    print("  Total effort:", dist1[target], "hours")
    print("  Steps       :", len(p) - 1)
    for a, b in zip(p, p[1:]):
        print(f"    {a} -> {b}: {attack[a][b]} h, {technique[(a, b)]}")
    print()

order_t, updates_t = [], {}
dijkstra_all(attack, START, order=order_t, updates=updates_t)
rows = []
for step, s in enumerate(order_t[:6], start=1):
    upd = ", ".join(f"{n} = {c}" for n, c in updates_t.get(s, []))
    rows.append([step, s, dist1[s], upd])
show_table(["Step", "System settled", "Effort so far (h)", "Distances updated in this step"], rows)

d_db, p_db = dijkstra_all(attack, DB)
print("Systems reached from", DB, ":", d_db)
print("Number of systems reached:", len(d_db), "of", len(attack))

bfs_p = bfs_path(attack, START, DB)
dij_p = get_path(parent1, DB)
show_table(["Algorithm", "Path", "Number of steps", "Total effort (h)"],
           [["BFS", " -> ".join(bfs_p), len(bfs_p) - 1, path_cost(attack, bfs_p)],
            ["Dijkstra", " -> ".join(dij_p), len(dij_p) - 1, path_cost(attack, dij_p)]])

wrong = copy_graph(attack)
for a in list(attack):
    for b, w in attack[a].items():
        if a not in wrong[b] or w < wrong[b][a]:
            wrong[b][a] = w
dist_wrong, _ = dijkstra_all(wrong, START)
changed = [(s, dist1.get(s), dist_wrong[s]) for s in order1 if dist1.get(s) != dist_wrong.get(s)]
print("Systems whose minimum effort changed:", len(changed))
show_table(["System", "Correct (directed)", "Wrong (undirected)"], changed)
print("\nCorrect effort to", DB, ":", dist1[DB], "| wrong:", dist_wrong[DB])

g = copy_graph(attack)
rows, rnd = [], 0
while True:
    d, par = dijkstra_all(g, START)
    if DB not in d:
        break
    rnd += 1
    p = get_path(par, DB)
    moves = [(a, b, g[a][b]) for a, b in zip(p, p[1:])]
    idx = max(range(len(moves)), key=lambda i: (moves[i][2], -i))
    a, b, w = moves[idx]
    rows.append([rnd, " -> ".join(p), d[DB], f"{a} -> {b} ({w} h)"])
    del g[a][b]
show_table(["Round", "Cheapest path to Database-Server", "Effort (hours)", "Move removed"], rows)
print(f"\nRounds needed until {DB} was unreachable: {rnd}")
print("Efforts per round:", [r[2] for r in rows])

reach0 = set(dist1)
res = []
for s in attack:
    if s in (START, DB):
        continue
    d, _ = dijkstra_all(remove_node(attack, s), START)
    new_eff = d.get(DB)
    lost = len((reach0 - {s}) - set(d))
    res.append([s, new_eff, lost])
res.sort(key=lambda r: (r[1] is None, r[1] if r[1] is not None else 0, r[0]))
show_table(["Removed system", f"New effort to {DB} (h)", "Systems no longer reachable"],
           [[r[0], "unreachable" if r[1] is None else r[1], r[2]] for r in res])
best = max([r for r in res if r[1] is not None], key=lambda r: r[1])
print(f"\nOriginal effort: {dist1[DB]} h. Largest increase: remove {best[0]} -> {best[1]} h (+{best[1] - dist1[DB]} h)")

into_db = [(a, b, w) for a in attack for b, w in attack[a].items() if b == DB]
print("Moves leading directly into", DB, ":", len(into_db))
for a, b, w in into_db:
    print(f"  {a} -> {b}: {w} h ({technique[(a, b)]})")
g2 = copy_graph(attack)
for a, b, w in into_db:
    del g2[a][b]
d2, _ = dijkstra_all(g2, START)
print("Reachable after removing them all:", DB in d2, "| other systems still reachable:", len(d2) - 1)


names = {r["id"].strip(): r["name"].strip() for r in read_rows("lab05_task2_device_names.csv")}
net = {n: {} for n in names}
link_type = {}
for r in read_rows("lab05_task2_network_times.csv"):
    a, b, m = r["device_a"].strip(), r["device_b"].strip(), int(r["minutes"])
    net[a][b] = m
    net[b][a] = m
    link_type[frozenset((a, b))] = (m, r["link_type"].strip())
print("Devices:", len(net), "| Connections:", sum(len(v) for v in net.values()) // 2)
PATIENT0 = "N28"
DB2, BUILD = "N08", "N23"
order2 = []
dist2, parent2 = dijkstra_all(net, PATIENT0, order=order2)
hops2 = bfs_hops(net, PATIENT0)
def named_path(p):
    return " -> ".join(names[x] for x in p)
rows = [[n, names[n], dist2[n], named_path(get_path(parent2, n))] for n in order2]
show_table(["Device ID", "Device name", "Infection time (min)", "Path (device names)"], rows)

p = get_path(parent2, DB2)
print("Database-Server (N08) infected at minute:", dist2[DB2])
print("Path:", named_path(p))
last = order2[-1]
print(f"Infected last: {last} ({names[last]}) at minute {dist2[last]}")

def infected_within(graph, start, minutes):
    d, _ = dijkstra_all(graph, start)
    return sorted([n for n in d if d[n] <= minutes], key=lambda n: (d[n], n))
rows = []
for m in (30, 60, 90):
    devs = infected_within(net, PATIENT0, m)
    rows.append([m, len(devs), ", ".join(f"{n} {names[n]}" for n in devs) if m == 30 else "-"])
show_table(["Minutes", "Number of infected devices", "Devices (30 minutes only)"], rows)

rows = [[n, names[n], dist2[n], hops2[n]] for n in order2]
show_table(["Device ID", "Device name", "Infection time (min)", "BFS hops"], rows)

pairs = []
for x in net:
    for y in net:
        if x != y and hops2[x] < hops2[y] and dist2[x] > dist2[y]:
            pairs.append((x, y))
print("Number of such pairs (X, Y):", len(pairs))
pairs.sort(key=lambda t: (-(dist2[t[0]] - dist2[t[1]]), t))
print("Three examples (largest time difference):")
for x, y in pairs[:3]:
    print(f"  X={x} {names[x]}: {hops2[x]} hops, minute {dist2[x]}  |  Y={y} {names[y]}: {hops2[y]} hops, minute {dist2[y]}")
print("\nSlowest link types:")
for (m, t) in sorted(set(link_type.values()), reverse=True)[:4]:
    print(f"  {m} min: {t}")

children = {}
for n, par in parent2.items():
    if par is not None:
        children.setdefault(par, []).append(n)
for par in children:
    children[par].sort(key=lambda n: (dist2[n], n))
def print_tree(n, level=0):
    print("    " * level + f"{n} {names[n]} (minute {dist2[n]})")
    for c in children.get(n, []):
        print_tree(c, level + 1)
print_tree(PATIENT0)
print("\nDevice that infected N08:", parent2[DB2], names[parent2[DB2]])

def count_desc(n):
    return sum(1 + count_desc(c) for c in children.get(n, []))
desc = sorted(((count_desc(n), n) for n in net), key=lambda t: (-t[0], t[1]))
show_table(["Rank", "Device", "Name", "Descendants"],
           [[i + 1, n, names[n], c] for i, (c, n) in enumerate(desc[:5])])

rows = []
for x in net:
    if x == PATIENT0:
        continue
    d, _ = dijkstra_all(remove_node(net, x), PATIENT0)
    rows.append([x, names[x], len(d), d.get(DB2, "never")])
rows.sort(key=lambda r: (r[2], r[0]))
show_table(["Removed", "Name", "(a) Devices infected", "(b) N08 infected at (min)"], rows)
small = [r for r in rows if r[2] <= 7]
print("\nDevices that stop the infection after at most 7 devices:")
for r in small:
    print(f"  {r[0]} {r[1]}: {r[2]} devices infected")

at40 = infected_within(net, PATIENT0, 40)
print("Infected at minute 40:", len(at40))
for n in at40:
    print(f"  {n} {names[n]} (minute {dist2[n]})")
print("Still clean:", len(net) - len(at40))

d3, p3 = dijkstra_all(remove_node(net, BUILD), PATIENT0)
print("Old: N08 at minute", dist2[DB2], "|", named_path(get_path(parent2, DB2)))
print("New: N08 at minute", d3[DB2], "|", named_path(get_path(p3, DB2)))
print("Minutes gained:", d3[DB2] - dist2[DB2])
print("N23 on the old path:", BUILD in get_path(parent2, DB2))
print("Devices infected in total after isolating N23:", len(d3))

print("Infection times of the first devices on the way in:")
for n in order2[:8]:
    print(f"  minute {dist2[n]:>3}: {n} {names[n]}")
for x in ["N27", "N15", "N04", "N03", "N02"]:
    d, _ = dijkstra_all(remove_node(net, x), PATIENT0)
    print(f"Isolate {x} {names[x]} before the spread: {len(d)} devices infected, N08: {d.get(DB2, 'never')}")

d_wo, _ = dijkstra_all(remove_node(net, DB2), PATIENT0)
rows = [[n, names[n], d_wo[n], m, d_wo[n] + m] for n, m in net[DB2].items() if n in d_wo]
rows.sort(key=lambda r: r[4])
show_table(["Neighbour of N08", "Name", "Neighbour infected at (min)", "Link (min)", "N08 reached via it at (min)"], rows)
print("\nIf N08 itself is isolated: devices infected =", len(d_wo), "(N08 never infected)")


road_list = [(r["origin"].strip(), r["destination"].strip(), float(r["distance"]))
             for r in read_rows("lab05_task3_pakistan_roads.csv")]
roads = {}
for a, b, km in road_list:
    roads.setdefault(a, {})[b] = km
    roads.setdefault(b, {})[a] = km
coordinates = {r["city"].strip(): (float(r["latitude"]), float(r["longitude"]))
               for r in read_rows("lab05_task3_city_coordinates.csv")}
print("Cities:", len(roads), "| Roads:", len(road_list), "| Coordinates:", len(coordinates))

def haversine(city1, city2):
    lat1, lon1 = map(math.radians, coordinates[city1])
    lat2, lon2 = map(math.radians, coordinates[city2])
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(min(1, a)))

rows = [[c, round(haversine(c, "Quetta"), 1)] for c in sorted(coordinates, key=lambda c: haversine(c, "Quetta"))]
show_table(["City", "Straight-line distance to Quetta (km)"], rows)

bad = [(a, b, km, round(haversine(a, b), 1)) for a, b, km in road_list if haversine(a, b) > km]
print("Roads where straight-line distance > road distance:", len(bad))
for x in bad:
    print("  ", x)
ratios = sorted((haversine(a, b) / km, a, b) for a, b, km in road_list)
print("Largest straight-line/road ratio: %.3f (%s - %s)" % ratios[-1])

def search(graph, start, goal, heuristic, log=None):
    counter = itertools.count()
    queue = [(heuristic(start, goal), next(counter), 0, start, [start])]
    best = {start: 0}
    expanded = 0
    while queue:
        f, _, g, city, path = heapq.heappop(queue)
        if g != best.get(city):
            continue
        expanded += 1
        if log is not None:
            log.append(city)
        if city == goal:
            return path, g, expanded
        for nb, km in graph[city].items():
            new_g = g + km
            if new_g < best.get(nb, INF):
                best[nb] = new_g
                heapq.heappush(queue, (new_g + heuristic(nb, goal), next(counter), new_g, nb, path + [nb]))
    return None, None, expanded

def h_zero(city, goal):
    return 0

h_hav = haversine

def h_double(city, goal):
    return 2 * haversine(city, goal)

_, d_dij, n_dij = search(roads, "Mardan", "Quetta", h_zero)
_, d_ast, n_ast = search(roads, "Mardan", "Quetta", h_hav)
print(f"Check with the manual (Mardan -> Quetta): Dijkstra {n_dij} cities, A* {n_ast} cities, {d_dij:.0f} km / {d_ast:.0f} km")

trips = [("Lahore", "Quetta"), ("Islamabad", "Quetta"), ("Karachi", "Lahore"),
         ("Peshawar", "Quetta"), ("Sialkot", "Sukkur")]
rows, savings, same = [], [], True
for s, t in trips:
    _, d_dij, e_dij = search(roads, s, t, h_zero)
    p_ast, d_ast, e_ast = search(roads, s, t, h_hav)
    same = same and d_dij == d_ast
    sv = (e_dij - e_ast) / e_dij * 100
    savings.append((e_dij - e_ast, sv))
    rows.append([f"{s} -> {t}", " -> ".join(p_ast), f"{d_ast:.0f}", e_dij, e_ast, f"{sv:.1f}"])
show_table(["Trip", "Route", "Distance (km)", "Expanded: Dijkstra", "Expanded: A*", "Saving (%)"], rows)
print("\nSame distance for every trip:", same)
print("Average saving: %.1f cities (%.1f %%)" % (sum(a for a, _ in savings) / 5, sum(b for _, b in savings) / 5))

fig, axes = plt.subplots(1, 2, figsize=(14, 7))
for ax, (title, h) in zip(axes, [("Dijkstra (h = 0)", h_zero), ("A* (Haversine)", h_hav)]):
    log = []
    path, dist, exp = search(roads, "Lahore", "Quetta", h, log=log)
    for a, b, km in road_list:
        ax.plot([coordinates[a][1], coordinates[b][1]], [coordinates[a][0], coordinates[b][0]], color="lightgray", zorder=1)
    ax.plot([coordinates[c][1] for c in path], [coordinates[c][0] for c in path], color="red", linewidth=3, zorder=2)
    for c, (lat, lon) in coordinates.items():
        ax.scatter(lon, lat, s=90, color="royalblue" if c in log else "lightgray", edgecolor="black", zorder=3)
        ax.annotate(c, (lon, lat), fontsize=7, xytext=(4, 4), textcoords="offset points")
    ax.set_title(f"{title}: {exp} cities expanded, {dist:.0f} km")
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
plt.tight_layout()
plt.savefig("lahore_quetta_map.png", dpi=110)
plt.show()

rows = []
for s, t in trips:
    _, d1, e1 = search(roads, s, t, h_hav)
    p2_, d2_, e2 = search(roads, s, t, h_double)
    rows.append([f"{s} -> {t}", f"{d1:.0f}", f"{d2_:.0f}", f"{d2_ - d1:.0f}", "yes" if d2_ == d1 else "NO",
                 e1, e2, " -> ".join(p2_)])
show_table(["Trip", "h = Haversine (km)", "h = 2 x Haversine (km)", "Extra km", "Still shortest?",
            "Exp. A*", "Exp. 2xH", "Route with 2 x Haversine"], rows)

best_path, best_d, _ = search(roads, "Lahore", "Quetta", h_hav)
print("Best route:", " -> ".join(best_path), f"({best_d:.0f} km)\n")
rows = []
for a, b in zip(best_path, best_path[1:]):
    pth, d, _ = search(remove_edge(roads, a, b, both_ways=True), "Lahore", "Quetta", h_hav)
    if pth is None:
        rows.append([f"{a} - {b}", "no route", "-", "-"])
    else:
        rows.append([f"{a} - {b}", " -> ".join(pth), f"{d:.0f}", f"{d - best_d:.0f}"])
show_table(["Road closed", "New best route", "Distance (km)", "Extra km"], rows)

single = [c for c, nb in roads.items() if len(nb) == 1]
print("Cities with exactly one road:", single)
for c in single:
    nb = list(roads[c])[0]
    closed = remove_edge(roads, c, nb, both_ways=True)
    pth, d, _ = search(closed, nb, c, h_hav)
    print(f"  {c}: only road is {c} - {nb} ({roads[c][nb]:.0f} km). After closing it, route from {nb} to {c}: {pth}")
