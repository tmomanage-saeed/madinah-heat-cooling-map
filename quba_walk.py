# Map 02: Quba Mosque <-> Masjid an-Nabawi pedestrian walkway (Quba Avenue).
# Basis: the walkway is the mapped pedestrian corridor (OSM footways, already in the "corr" layer as k='ped')
# that links Masjid Quba to the Haram; pilgrims walk it in both directions. Two parallel footways are found
# with a shortest path on the pedestrian corridor network (the second run avoids the first path's edges).
# Output: key "quba" = list of paths [[lon,lat],...] (Quba -> Haram), used to animate walkers both ways.
import os, json, math, heapq
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "madinah_data_v4.json")
d = json.load(open(OUT, encoding="utf-8"))
QUBA = (39.61747, 24.44049)          # Masjid Quba (south end of the walkway)
HARAM = (39.6107, 24.4655)           # south side of the Masjid an-Nabawi plaza
dist = lambda a, b: math.hypot((a[0] - b[0]) * 101200, (a[1] - b[1]) * 110900)
key = lambda p: (round(p[0], 5), round(p[1], 5))
G = {}
for f in d["corr"]["features"]:
    if f["properties"].get("k") != "ped": continue
    g = f["geometry"]; parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
    for ln in parts:
        for a, b in zip(ln, ln[1:]):
            ka, kb = key(a), key(b); w = dist(a, b)
            G.setdefault(ka, {})[kb] = w; G.setdefault(kb, {})[ka] = w
# join near-touching ends (gaps below 12 m between footway pieces)
nodes = list(G)
for i, a in enumerate(nodes):
    for b in nodes[i + 1:]:
        if b not in G[a] and dist(a, b) < 12: G[a][b] = G[b][a] = dist(a, b) + 2
near = lambda p: min(G, key=lambda n: dist(n, p))
def path(src, dst, pen):
    D_ = {src: 0}; prev = {}; q = [(0, src)]
    while q:
        c, n = heapq.heappop(q)
        if n == dst: break
        if c > D_[n]: continue
        for m, w in G[n].items():
            w2 = w * (8 if (n, m) in pen or (m, n) in pen else 1)
            if c + w2 < D_.get(m, 1e18): D_[m] = c + w2; prev[m] = n; heapq.heappush(q, (c + w2, m))
    if dst not in prev: return None
    p = [dst]
    while p[-1] != src: p.append(prev[p[-1]])
    return p[::-1]
s, t = near(QUBA), near(HARAM)
print("snap", round(dist(s, QUBA)), "m /", round(dist(t, HARAM)), "m")
p1 = path(s, t, set()); pen = set(zip(p1, p1[1:])); p2 = path(s, t, pen)
L = lambda p: sum(dist(a, b) for a, b in zip(p, p[1:]))
shared = len(set(p1) & set(p2)) / len(p2)
print("path 1", round(L(p1)), "m; path 2", round(L(p2)), "m; shared nodes", round(100 * shared), "%")
d["quba"] = [[list(n) for n in p1], [list(n) for n in p2]]
json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
