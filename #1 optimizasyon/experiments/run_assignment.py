import config
from src.data_loader import load_data
from src.assignment_model import (Weights, build_assignment_qubo,
                                  decode_assignment, check_assignment)
from src.solvers import solve
from src.diagnostics import capacity_precheck


def run_assignment_experiment(K=None, Q=None, weights=None, method="sa", **solver_kw):
    K = K or config.NUM_VEHICLES
    Q = Q or config.CAPACITY
    if Q is None:
        raise ValueError("Kapasite yok: config.CAPACITY değerini gir")
    inst = load_data()
    print(f"Araç sayısı K={K}, kapasite Q={Q}")
    issues = capacity_precheck(inst, K, Q)
    if issues:
        raise ValueError("Kapasite verisi tutarsız:\n  - " + "\n  - ".join(issues))
    q = build_assignment_qubo(inst, K, Q, weights or Weights())
    print(f"QUBO: {q.n} değişken, {len(q.quad)} ikinci derece terim")

    res = solve(q, method, **solver_kw)
    print(f"Çözücü: {res.method}, {res.seconds:.1f} sn, en iyi enerji {res.energy:.2f}")

    ids = inst.customer_ids
    feasible = [(s, e) for s, e in res.top
                if check_assignment(inst, decode_assignment(s, ids, K), K, Q)["feasible"]]
    print(f"En iyi {len(res.top)} örnekten uygun olan: {len(feasible)}")

    best_sample = feasible[0][0] if feasible else res.sample
    assign = decode_assignment(best_sample, ids, K)
    rep = check_assignment(inst, assign, K, Q)
    print("Uygun:", rep["feasible"], "| ham mesafe maliyeti:", round(rep["distance"]))
    if not rep["feasible"]:
        print("  atanmamış:", rep["unassigned"])
        print("  kapasite aşımı:", rep["overload"])
        print("  zaman çakışması:", rep["conflicts"])
    return {"assign": assign, "report": rep, "result": res, "qubo": q}