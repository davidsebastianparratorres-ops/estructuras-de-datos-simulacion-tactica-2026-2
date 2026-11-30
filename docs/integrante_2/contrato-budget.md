# Contrato Budget - Integrante 2

Contrato listo para retomar `test/budget` después del merge con `origin/main`.

## Fuente única de presupuesto

- **Dueño del estado**: `Scenery.available_budget`.
- **Gasto**: `Scenery.spend_budget(amount: float) -> None`
  - valida monto finito y no negativo;
  - lanza `ValueError("Presupuesto insuficiente.")` si no alcanza;
  - descuenta del saldo compartido.
- **Ingreso**: `Scenery.credit_budget(amount: float) -> None`
  - valida monto finito y no negativo;
  - suma al saldo compartido.

No usar `Budget.py` ni saldos paralelos. Helicóptero, compras y recompensas deben usar el mismo presupuesto.

## EconomyManager

Ubicación: `src/controllers/EconomyManager.py`.

```python
EconomyManager(scenery: Scenery, base: Base | None = None)
```

- `available_budget` (property): lee `scenery.available_budget`.
- `buy_soldier(soldier_type: TypeSoldier) -> Soldier | None`
  - obtiene costo desde `SOLDIER_CATALOG`;
  - si no alcanza, retorna `None` y **no muta estado**;
  - gasta con `scenery.spend_budget(cost)`;
  - crea `Soldier.from_catalog(generated_id, soldier_type)`;
  - registra el soldado en `manager.soldiers`;
  - si hay `base`, registra en `base.soldiers` sin duplicar;
  - retorna el `Soldier`.
- `reward(machine_id: str, machine_type: TypeMachine) -> int`
  - si `machine_id` ya fue recompensada, retorna `0` y **no acredita**;
  - obtiene recompensa desde `MACHINE_CATALOG`;
  - marca `machine_id` como recompensada;
  - acredita con `scenery.credit_budget(reward)`;
  - retorna monto acreditado.

## Modelos relevantes

### Soldier

Campos mínimos actuales:
- `id: str`
- `cost: int`
- `type: TypeSoldier`
- `damage: int`
- `range_base: int`
- `frequency: float`
- `in_transit: bool = False`

Factory: `Soldier.from_catalog(soldier_id: str, soldier_type: TypeSoldier) -> Soldier`.

### Machine

Campos mínimos actuales:
- `type: TypeMachine`
- `id: str`
- `max_resistance: int`
- `reward: int`
- `current_resistance: int` (init en `__post_init__`)
- `reward_claimed: bool = False`
- `is_alive` property

Factory: `Machine.from_catalog(machine_id: str, machine_type: TypeMachine) -> Machine`.

## Adaptación esperada de `tests/test_budget.py`

Cuando se retomen tests en `test/budget`:

1. Reemplazar `from src.models.Budget import Budget` por creación de `Scenery` con `Parameters(initial_budget=...)` y grafos mínimos válidos, o por helper de fixture.
2. Reemplazar `Budget(...).available/can_afford/spend/add_reward` por `scenery.available_budget/spend_budget/credit_budget`.
3. Instanciar `EconomyManager(scenery=scenery, base=None)` (o con base real si la prueba lo requiere).
4. Mantener casos: saldo inicial, gasto suficiente/insuficiente, no saldo negativo, recompensa, recompensa habilita gasto, recompensa no duplicada por `machine_id`, compra con/sin saldo.
5. Ajustar asserts a contrato actual: `buy_soldier` retorna `Soldier`; costo infantry = 100; recompensa tank = 150.

## Notas

- `ScenarioController` ya usa `scenery.available_budget` y `spend_budget` para helicóptero.
- `ScenarioLoader` crea convoy con `Machine.from_catalog`.
- La deduplicación de recompensa está en `EconomyManager._rewarded_machine_ids`; el modelo `Machine.reward_claimed` queda disponible para integración futura.