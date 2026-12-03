"""Atama aşaması: 47 müşteri -> K araç, QUBO olarak.

x[i,k] = 1  <=>  müşteri i, araç k'ya atanmış.
Terimler: (1) herkes tam bir araca, (2) kapasite (teslim ve alım ayrı),
(3) zaman penceresi çakışan çiftler aynı araçta olamaz, (4) yakınlık.
"""
from dataclasses import dataclass
from itertools import combinations

from src.conflicts import conflict_pairs
from src.qubo import QUBO


@dataclass
class Weights:
    onehot: float = 50.0
    capacity: float = 200.0
    conflict: float = 50.0
    distance: float = 1.0
    slack_bits: int = 6


def x(i, k):
    return ("x", i, k)


def build_assignment_qubo(inst, K, Q, w=None):
    w = w or Weights()
    ids = inst.customer_ids
    q = QUBO()

    # (1) her müşteri tam bir araca
    for i in ids:
        q.add_sq([(x(i, k), 1.0) for k in range(K)], -1.0, w.onehot)

    # (2) kapasite: yükler Q'ya bölünerek [0,1] aralığına normalize edilir
    denom = 2 ** w.slack_bits - 1
    for k in range(K):
        for kind, group in (("d", inst.delivery), ("p", inst.pickup)):
            terms = [(x(i, k), inst.customers[i]["weight"] / Q) for i in group]
            terms += [(("s", kind, k, m), 2 ** m / denom) for m in range(w.slack_bits)]
            q.add_sq(terms, -1.0, w.capacity)

    # (3) zaman penceresi çakışması
    conflicts = conflict_pairs(inst)
    for i, j in conflicts:
        for k in range(K):
            q.add_quad(x(i, k), x(j, k), w.conflict)

    # (4) yakınlık: simetrik mesafe, en büyük mesafeye bölünmüş
    d = inst.dist_sym
    dmax = max(d[i, j] for i, j in combinations(ids, 2))
    for i, j in combinations(ids, 2):
        for k in range(K):
            q.add_quad(x(i, k), x(j, k), w.distance * d[i, j] / dmax)
    return q


def decode_assignment(sample, ids, K):
    """{müşteri id: araç} döner; tam bir araca atanmamışsa None."""
    out = {}
    for i in ids:
        ks = [k for k in range(K) if sample.get(x(i, k), 0) == 1]
        out[i] = ks[0] if len(ks) == 1 else None
    return out


def check_assignment(inst, assign, K, Q):
    """Atamanın uygunluğunu ve ham maliyetini (metre) hesaplar."""
    conflicts = conflict_pairs(inst)
    report = {"unassigned": [i for i, k in assign.items() if k is None],
              "overload": [], "conflicts": [], "distance": 0.0}
    d = inst.dist_sym
    for k in range(K):
        m = [i for i, kk in assign.items() if kk == k]
        dl = sum(inst.customers[i]["weight"] for i in m if i in inst.delivery)
        pk = sum(inst.customers[i]["weight"] for i in m if i in inst.pickup)
        if dl > Q:
            report["overload"].append((k, "teslim", dl))
        if pk > Q:
            report["overload"].append((k, "alım", pk))
        for i, j in combinations(sorted(m), 2):
            if (i, j) in conflicts:
                report["conflicts"].append((k, i, j))
            report["distance"] += d[i, j]
    report["feasible"] = not (report["unassigned"] or report["overload"] or report["conflicts"])
    return report