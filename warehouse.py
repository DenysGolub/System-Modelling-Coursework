class Warehouse:
    def __init__(self, stock):
        self.stock = stock
        self.daily_stock = []

    def supply(self, qty):
        sent = min(qty, self.stock)
        self.stock -= sent
        return sent

    def receive(self, qty):
        self.stock += qty

    def record(self):
        self.daily_stock.append(self.stock)
