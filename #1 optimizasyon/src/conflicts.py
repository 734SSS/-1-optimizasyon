"""Zaman penceresine göre 'aynı araçta olamaz' çiftleri.

Alt sınır mantığı: depodan t=0'da çıkıldığı varsayılır, her müşteriye
en erken varış = max(Arr, depodan seyahat süresi). Bu alt sınırla bile
yetişilemiyorsa, araya başka müşteri girse de yetişilemez. Yani bulunan
çakışmalar kesindir (yanlış alarm vermez).
"""
from itertools import combinations


def earliest_start(inst, i):
    c = inst.customers[i]
    return max(c["arr"], inst.tt[inst.depot, i])


def can_follow(inst, i, j):
    """i'den hemen sonra j'ye zamanında varılabilir mi?"""
    leave_i = earliest_start(inst, i) + inst.customers[i]["service"]
    return leave_i + inst.tt[i, j] <= inst.customers[j]["due"]


def unreachable(inst):
    """Depodan doğrudan bile pencereye yetişilemeyen müşteriler."""
    return [i for i in inst.customer_ids
            if earliest_start(inst, i) > inst.customers[i]["due"]]


def conflict_pairs(inst):
    return {(i, j) for i, j in combinations(inst.customer_ids, 2)
            if not can_follow(inst, i, j) and not can_follow(inst, j, i)}