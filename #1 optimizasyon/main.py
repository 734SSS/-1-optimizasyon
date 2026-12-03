import config
from src.data_loader import load_data
from src.conflicts import conflict_pairs, unreachable
from src.diagnostics import asymmetry, colocated_groups, other_node_summary
from experiments.run_assignment import run_assignment_experiment


def describe_data():
    inst = load_data()
    n_c = len(inst.customers)
    print(f"Matris boyutu: {inst.dist.shape}")
    print(f"Müşteri: {n_c}  (teslimat {len(inst.delivery)}, alım {len(inst.pickup)})")
    print(f"Müşteri olmayan düğümler: {len(inst.other_nodes)}  {other_node_summary(inst)}")
    print(f"Mesafe matrisi asimetrisi (en büyük fark): {asymmetry(inst):.2f}")

    groups = colocated_groups(inst, tol=1.0)
    multi = [g for g in groups if len(g) > 1]
    print(f"Farklı konum sayısı: {len(groups)} (aynı konumda birden fazla müşteri olan grup: {len(multi)})")
    for g in multi:
        print("   aynı konum:", g)

    w = [c["weight"] for c in inst.customers.values()]
    print(f"Ağırlık: min {min(w):.0f}, max {max(w):.0f}, "
          f"toplam teslim {sum(inst.customers[i]['weight'] for i in inst.delivery):.0f}, "
          f"toplam alım {sum(inst.customers[i]['weight'] for i in inst.pickup):.0f}")
    if config.CAPACITY is None:
        print("UYARI: config.CAPACITY henüz girilmedi")

    print("Ulaşılamayan müşteriler:", unreachable(inst))
    pairs = conflict_pairs(inst)
    print(f"Zaman çakışan çift sayısı: {len(pairs)} / {n_c*(n_c-1)//2}")


def main():
    describe_data()
    if config.CAPACITY is not None:
        print("\n--- Atama deneyi ---")
        run_assignment_experiment(num_reads=300, num_sweeps=3000, seed=1)


if __name__ == "__main__":
    main()