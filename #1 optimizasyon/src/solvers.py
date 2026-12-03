"""QUBO çözücüler. Hepsi aynı arayüzü kullanır: solve(qubo, method, **kw)."""
import time
from dataclasses import dataclass


@dataclass
class SolveResult:
    sample: dict          # en düşük enerjili örnek: {değişken adı: 0/1}
    energy: float
    seconds: float
    method: str
    top: list             # [(örnek, enerji), ...] en iyi birkaç örnek


def solve_sa(qubo, num_reads=500, num_sweeps=5000, seed=None, keep=50):
    try:
        from dwave.samplers import SimulatedAnnealingSampler   # yeni paket (dwave-samplers)
    except ImportError:
        from neal import SimulatedAnnealingSampler              # eski paket (dwave-neal)
    names = {i: n for n, i in qubo.idx.items()}
    t0 = time.perf_counter()
    res = SimulatedAnnealingSampler().sample(
        qubo.to_bqm(), num_reads=num_reads, num_sweeps=num_sweeps, seed=seed)
    sec = time.perf_counter() - t0
    top = []
    for d in res.data(["sample", "energy"], sorted_by="energy"):
        top.append(({names[i]: int(v) for i, v in d.sample.items()}, float(d.energy)))
        if len(top) >= keep:
            break
    return SolveResult(top[0][0], top[0][1], sec, "sa", top)


def solve_leap_hybrid(qubo, **kw):
    raise NotImplementedError("Leap hesabı hazır olunca dwave-ocean-sdk ile buraya yazılacak")


def solve(qubo, method="sa", **kw):
    methods = {"sa": solve_sa, "leap": solve_leap_hybrid}
    return methods[method](qubo, **kw)