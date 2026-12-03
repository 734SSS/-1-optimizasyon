from dataclasses import dataclass, field

import numpy as np
import pandas as pd

import config

REQUIRED_COLS = ["id", "stop_type", "weight", "Stop Duration", "Arr", "Due"]


@dataclass
class Instance:
    customers: dict            # id -> {type, weight, service, arr, due}
    dist: np.ndarray           # mesafe matrisi (depo dahil)
    tt: np.ndarray             # seyahat süresi matrisi (saniye)
    delivery: list = field(default_factory=list)
    pickup: list = field(default_factory=list)
    depot: int = 0
    other_nodes: dict = field(default_factory=dict)   # müşteri olmayan düğümler: id -> stop_type

    @property
    def customer_ids(self):
        return sorted(self.customers)

    @property
    def dist_sym(self):
        """Matris asimetrik olabilir; yakınlık terimi için simetrik ortalama."""
        return (self.dist + self.dist.T) / 2


def load_data(features_csv=None, dist_csv=None, time_csv=None, depot=None):
    features_csv = features_csv or config.FEATURES_CSV
    dist_csv = dist_csv or config.DIST_CSV
    time_csv = time_csv or config.TIME_CSV
    depot = config.DEPOT if depot is None else depot

    df = pd.read_csv(features_csv)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"CSV'de eksik sütunlar: {missing}. Mevcut: {list(df.columns)}")

    dist = pd.read_csv(dist_csv, header=None).to_numpy(dtype=float)
    tt = pd.read_csv(time_csv, header=None).to_numpy(dtype=float)
    if dist.shape != tt.shape or dist.shape[0] != dist.shape[1]:
        raise ValueError(f"Matrisler kare ve aynı boyutta olmalı: {dist.shape} vs {tt.shape}")

    customers, delivery, pickup, other = {}, [], [], {}
    for _, row in df.iterrows():
        node_id = int(row["id"])
        if node_id == depot:
            continue
        kind = str(row["stop_type"]).strip()
        if kind not in ("Delivery", "Pickup"):
            other[node_id] = kind          # depo kopyası, şarj istasyonu vb.
            continue
        if node_id in customers:
            raise ValueError(f"Tekrarlanan id: {node_id}")
        customers[node_id] = {
            "type": kind,
            "weight": float(row["weight"]),
            "service": float(row["Stop Duration"]),
            "arr": float(row["Arr"]),
            "due": float(row["Due"]),
        }
        (delivery if kind == "Delivery" else pickup).append(node_id)

    if max(customers) >= dist.shape[0]:
        raise ValueError(
            f"id'ler matris indeksine uymuyor: en büyük id {max(customers)}, "
            f"matris boyutu {dist.shape[0]}"
        )
    return Instance(customers, dist, tt, delivery, pickup, depot, other)