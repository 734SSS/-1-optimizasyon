"""Genel QUBO sınıfı: değişkenleri isimle tanımlar, ceza terimlerini açar."""
import itertools


class QUBO:
    def __init__(self):
        self.idx = {}      # değişken adı -> indeks
        self.lin = {}      # indeks -> doğrusal katsayı
        self.quad = {}     # (i, j), i<j -> ikinci derece katsayı
        self.offset = 0.0

    @property
    def n(self):
        return len(self.idx)

    def var(self, name):
        if name not in self.idx:
            self.idx[name] = len(self.idx)
        return self.idx[name]

    def add_linear(self, name, w):
        i = self.var(name)
        self.lin[i] = self.lin.get(i, 0.0) + w

    def add_quad(self, a, b, w):
        if a == b:                      # v*v = v
            self.add_linear(a, w)
            return
        i, j = sorted((self.var(a), self.var(b)))
        self.quad[(i, j)] = self.quad.get((i, j), 0.0) + w

    def add_sq(self, terms, c, w):
        """w * (sum(a*v) + c)^2 ifadesini QUBO'ya açar. terms = [(ad, a), ...]"""
        for name, a in terms:
            self.add_linear(name, w * (a * a + 2 * c * a))
        for (n1, a1), (n2, a2) in itertools.combinations(terms, 2):
            self.add_quad(n1, n2, 2 * w * a1 * a2)
        self.offset += w * c * c

    def energy(self, sample):
        """sample: {değişken adı: 0/1}"""
        e = self.offset
        by_idx = {i: sample.get(name, 0) for name, i in self.idx.items()}
        e += sum(w * by_idx[i] for i, w in self.lin.items())
        e += sum(w * by_idx[i] * by_idx[j] for (i, j), w in self.quad.items())
        return e

    def to_bqm(self):
        import dimod
        return dimod.BinaryQuadraticModel(
            {i: float(w) for i, w in self.lin.items()} | {i: 0.0 for i in range(self.n) if i not in self.lin},
            {k: float(w) for k, w in self.quad.items()},
            float(self.offset), "BINARY")