# Contratos y modelos - Integrante 2

## Reglas de dominio (respaldadas por PDFs)

### Combate (Proyecto, sección 5)

- Torres seleccionadas admiten máximo 3 soldados.
- Tras llegar a una torre, un soldado puede atacar en el siguiente instante de actualización de combate.
- Alcance efectivo: `Ref = Rbase * (1 + beta * z)`, con `beta >= 0`, `z >= 0`.
- Infantería y francotirador atacan a la máquina viva con menor resistencia actual; empate por ID.
- Artillero aplica daño a todas las unidades enemigas vivas dentro de alcance.
- Cada unidad enemiga eliminada genera una única recompensa.

| Unidad | Costo | Daño | Alcance base | Frecuencia |
|---|---:|---:|---:|---:|
| Infantry | 100 | 10 | 5 | 1 ataque/s |
| Sniper | 300 | 50 | 20 | 0.5 ataques/s |
| Artillery | 500 | 100 | 15 | 0.2 ataques/s |

### Convoy y peligro (Proyecto, sección 6)

- Tipos de máquina: Tank 200 HP / 150, Truck 100 HP / 100, Robot soldier 50 HP / 50.
- Todas las unidades vivas comparten posición y ruta como formación compacta.
- Tiempo de corredor: `t(e) = l(e) / v(e)`.
- Daño estimado en punto `q`: `D(q) = sum(ds * fs)` para soldados que alcanzan `q`.
- Artillero cuenta una sola vez por soldado en la estimación de peligro.
- Peligro promedio: media de `D(q)` en inicio, punto medio y final.
- Daño potencial: `P(e) = promedio * t(e)`.
- Peso de navegación: `w(e) = t(e) + alpha * P(e)`, `alpha >= 0`.
- En cada intersección recalcular pesos, buscar mejor camino a salida y recorrer solo el primer corredor.
- No cambiar dirección durante el recorrido de un corredor.
- Si el mejor primer paso es retroceder al vértice inmediatamente anterior, usar alternativa con primer paso diferente si existe; si no, permitir retroceso.

### Economía (Proyecto, sección 10)

- Presupuesto inicial desde JSON.
- Comprar soldados y autorizar vuelos consumen presupuesto; traslados terrestres no.
- Recompensa por máquina destruida se incorpora una sola vez.
- Ninguna operación puede generar saldo negativo.
- Distinguir recursos disponibles y reservados.

## Contratos objetivo (Reparto)

```python
buy_soldier(soldier_type)
calculate_edge_danger(edge_m)
choose_next_convoy_edge(current_vertex)
resolve_combat_tick(current_time)
```

Sugerencia de ubicación (a confirmar con el equipo): `src/controllers/` para lógica (`EconomyManager.py`, `CombatManager.py`, `DangerService.py`/`ConvoyNavigator.py`) y modelos pequeños en `src/models/` solo si representan estado del dominio.

## Mapeo con código actual

| Necesidad | Estado actual | Archivo | Observación |
|---|---|---|---|
| Presupuesto | Parcial | `src/models/Budget.py` | Tiene `available`, `can_afford`, `spend`, `add_reward`; no maneja reservado. |
| Soldado | Parcial | `src/models/Soldier.py` | Tiene campos básicos; falta modelo claro para alcance base, estado, torre/posición, cooldown/ataque. |
| Tipo soldado | Parcial | `src/models/TypeSoldier.py` | Usa `from enum import enum` y `class TypeSoldier(str,enum)`: inválido en Python; debe corregirse. |
| Máquina/enemigo | Parcial | `src/models/Machine.py` | Tiene `resistence` y `reward`; falta resistencia actual, estado vivo/muerto, marca de recompensa acreditada. |
| Tipo máquina | Parcial | `src/models/TypeMachine.py` | Mismo problema de `Enum`; valores `tank/truck/robot_soldier`. |
| Torre | Parcial | `src/models/Tower.py` | Tiene `surveillance_radius`, `height`, `is_built`, `reserved_soldiers`; falta definir ocupantes actuales y capacidad efectiva. |
| Arista G_M | Parcial | `src/models/EdgeM.py` | Tiene `speed` y `long`; PDF/README usan `length`. `t(e)` depende de esto. |
| Grafo G_M | Parcial | `src/models/GraphM.py` | Estructura mínima; falta API de adyacencia/búsqueda usada por Dijkstra. |
| Parámetros | Parcial | `src/models/Parameters.py` | Incluye `alpha_danger` y `beta_height`; faltan parámetros útiles si se requieren por contrato. |
| Escenario | Parcial | `src/models/Scenery.py` | Solo contiene grafos y parámetros; no incluye convoy, presupuesto inicial, máquinas vivas ni estado de simulación. |
| Carga JSON | Parcial | `src/controllers/ScenarioLoader.py` | Debe verificarse contra README y modelos; no asumir compatibilidad completa. |
| Economía/combate/peligro/convoy | Ausente | - | No hay controladores para puntos 5, 6 y 10. |

## Brechas / preguntas abiertas

1. **Nombre de campo en EdgeM**: ¿se normaliza a `length` o se mantiene `long` con adaptador? Afecta `ScenarioLoader`, modelos y pruebas.
2. **Estado de Machine**: ¿`resistence` es máxima o actual? El combate necesita resistencia actual y saber si está viva.
3. **Ocupación de torre**: ¿`reserved_soldiers` son reservas o también ocupantes? La regla exige máximo 3 incluyendo reservas.
4. **Ubicación de soldados**: ¿el soldado conoce su torre/estado, o lo gestiona un controlador? Necesario para "estacionado en torre construida".
5. **Frecuencia de ataque**: el PDF la da en ataques/s; el tick puede ser de 1s. Definir si se acumula cooldown fraccional o se dispara por múltiplos de segundo.
6. **API de economía**: `tests/test_budget.py` espera `src.controllers.EconomyManager` y métodos `reward`/`buy_soldier`; falta confirmar firma definitiva con el equipo.
7. **Convoy**: ¿estado en `Scenery`, en controlador, o nuevo modelo? Debe incluir vértice actual, arista en curso, progreso temporal y último vértice para regla de retroceso.

## Invariantes que debe proteger Integrante 2

- No saldo negativo.
- No doble recompensa por la misma máquina.
- Máquina eliminada no recibe ataques ni genera recompensa.
- Soldado en tránsito no ataca.
- El convoy no cambia de dirección a mitad de corredor.
- El cálculo de peligro usa torres construidas y alcance efectivo correcto.
- La ruta reactiva respeta `alpha_danger` y la regla de retroceso inmediato.