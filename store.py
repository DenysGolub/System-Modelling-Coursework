import numpy as np
class Store:
    def __init__(self, name, stock, norm, lam):
        self.name = name
        self.stock = stock
        self.norm = norm
        self.lam = lam
        self.unsatisfied_days = 0
        self.daily_stock = []

    def sell(self):
        demand = np.random.poisson(self.lam)
        if demand > self.stock:
            self.unsatisfied_days += 1
            self.stock = 0
        else:
            self.stock -= demand
        self.daily_stock.append(self.stock)
