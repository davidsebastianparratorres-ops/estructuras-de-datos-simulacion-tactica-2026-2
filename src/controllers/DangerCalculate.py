class DangerCalculate:
    def __init__(self, long: float, speed: float, alpha_danger: float = 1.0):
        self.long = long
        self.speed = speed
        self.alpha_danger = alpha_danger

    def time(self) -> float | None:
        if self.speed <= 0:
            print("No es válido dividir por menos o igual a 0")
            return None
        return self.long / self.speed

    def avg_rate(self, r_start: float, r_mid: float, r_end: float) -> float:
        return (r_start + r_mid + r_end) / 3

    def potencial(self, r_start: float, r_mid: float, r_end: float) -> float | None:
        t = self.time()
        if t is None:
            return None
        promedio_tasas = self.avg_rate(r_start, r_mid, r_end)
        return promedio_tasas * t

    def danger(self, r_start: float, r_mid: float, r_end: float) -> float | None:
        pot = self.potencial(r_start, r_mid, r_end)
        if pot is None:
            return None
        return pot * self.alpha_danger