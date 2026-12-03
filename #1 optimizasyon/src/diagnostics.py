"""Veriyi tanımak için yardımcılar (çözümden önce çalıştır)."""
from collections import Counter

import numpy as np


def asymmetry(inst):
    """En büyük |d[i,j] - d[j,i]| (matris asimetrik mi?)."""
    return float(np.abs(inst.dist - inst.dist.T).max())


def colocated_groups(inst, tol=1.0):
    """Mesafesi <= tol olan müşteriler aynı konumda sayılır; gruplar döner."""
    d = inst.dist_sym
    left, groups = set(inst.customer_ids), []
    while left:
        stack, group = [left.pop()], []
        while stack:
            i = stack.pop()
            group.append(i)
            near = [j for j in list(left) if d[i, j] <= tol]
            for j in near:
                left.discard(j)
            stack.extend(near)
        groups.append(sorted(group))
    return sorted(groups)


def other_node_summary(inst):
    return dict(Counter(inst.other_nodes.values()))


def capacity_precheck(inst, K, Q):
    """Çözücüyü çalıştırmadan önce kapasite verisi tutarlı mı? Sorunları liste olarak döner."""
    issues = []
    w = {i: c["weight"] for i, c in inst.customers.items()}
    too_big = sorted(i for i, v in w.items() if v > Q)
    if too_big:
        issues.append(f"Kapasite ({Q}) bazı müşterilerin tek başına ağırlığından küçük: "
                      f"{too_big[:5]}{'...' if len(too_big) > 5 else ''} "
                      f"(en ağır müşteri {max(w.values()):.0f}). Birim uyuşmuyor olabilir.")
    for name, group in (("teslim", inst.delivery), ("alım", inst.pickup)):
        total = sum(w[i] for i in group)
        if total > K * Q:
            issues.append(f"Toplam {name} yükü {total:.0f}, {K} aracın toplam kapasitesi {K * Q:.0f}'i aşıyor.")
    return issues