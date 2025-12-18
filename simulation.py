import numpy as np
from store import Store
from warehouse import Warehouse
class Simulation:
    def __init__(self, p):
        self.days = p["days"]
        self.num_stores = p["num_stores"]
        self.lam = p["lambda"]
        self.store_norm = p["store_norm"]
        self.req_interval = p["req_interval"]

        self.stores = [
            Store(f"Магазин {i+1}", p["store_init"], self.store_norm, self.lam)
            for i in range(self.num_stores)
        ]
        self.warehouse = Warehouse(p["warehouse_init"])

        self.pending_store = []
        self.pending_factory = [(30, 1800), (60, 1800), (90, 1800)]

        self.store_mu = p["store_mu"]
        self.store_sigma = p["store_sigma"]
        self.factory_mu = p["factory_mu"]
        self.factory_sigma = p["factory_sigma"]

    def store_delivery_time(self):
        return max(1, int(np.random.normal(self.store_mu, self.store_sigma)))

    def factory_lead_time(self):
        t = int(np.random.normal(self.factory_mu, self.factory_sigma))
        return max(60, min(120, t))

    def run(self):
        for day in range(self.days):

            for d, q in list(self.pending_factory):
                if d == day:
                    self.warehouse.receive(q)
                    self.pending_factory.remove((d, q))

            for d, s, q in list(self.pending_store):
                if d == day:
                    s.stock += q
                    self.pending_store.remove((d, s, q))

            if day % self.req_interval == 0:
                for s in self.stores:
                    need = s.norm - s.stock
                    if need > 0:
                        sent = self.warehouse.supply(need)
                        self.pending_store.append(
                            (day + 1 + self.store_delivery_time(), s, sent)
                        )

            if day % self.req_interval == 0:
                expected = int(self.num_stores * self.lam * self.factory_mu * 1.2)
                if self.warehouse.stock < expected:
                    self.pending_factory.append(
                        (day + self.factory_lead_time(), expected)
                    )

            # попит
            for s in self.stores:
                s.sell()

            self.warehouse.record()

    def stats(self):
        return {
            "warehouse_mean": np.mean(self.warehouse.daily_stock),
            "warehouse_min": np.min(self.warehouse.daily_stock),
            "warehouse_max": np.max(self.warehouse.daily_stock),
            "store_probs": [s.unsatisfied_days / self.days for s in self.stores]
        }
