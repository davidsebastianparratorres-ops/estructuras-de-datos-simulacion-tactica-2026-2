class Budget:
    def __init__(self, initial_budget: float):
        self.available = initial_budget

    def can_afford(self, amount: float) -> bool:
        return amount <= self.available

    def spend(self, amount: float) -> bool:
        if not self.can_afford(amount):
            return False
        self.available -= amount
        return True

    def add_reward(self, amount: float) -> None:
        self.available += amount