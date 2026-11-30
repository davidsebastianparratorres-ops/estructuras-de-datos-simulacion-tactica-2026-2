# Plan de ejecución - Integrante 2

## Objetivo

Implementar la lógica backend de peligro, navegación reactiva del convoy, combate y economía, con contratos claros para que el Integrante 3 pueda orquestar la simulación sin depender de Pygame.

## Contrato esperado por reparto

El reparto define estas exposiciones para Integrante 2:

- `buy_soldier(soldier_type)`
- `calculate_edge_danger(edge_m)`
- `choose_next_convoy_edge(current_vertex)`
- `resolve_combat_tick(current_time)`

> Nota: son contratos objetivo del reparto; antes de codificarlos, confirmar firmas finales, ubicación de clases/módulos y dependencias reales (`GraphM`, torres construidas, convoy, presupuesto, base).

## Fases propuestas

### Fase 0 - Alinear modelo de dominio

- [ ] Corregir enums: `TypeSoldier` y `TypeMachine` deben heredar de `Enum`/`str, Enum` usable por Python; hoy usan `enum` (nombre incorrecto).
- [ ] Completar `Soldier` con datos necesarios para combate/alcance: tipo, costo, daño, frecuencia, alcance base, estado/ubicación según diseño acordado.
- [ ] Completar `Machine` con resistencia actual/viva y recompensa acreditable una sola vez; conservar identidad.
- [ ] Revisar `EdgeM`: el PDF usa `length` y `speed`; el modelo actual usa `long`. Alinear nombre o proveer compatibilidad explícita.
- [ ] Confirmar cómo se representa "soldado estacionado en torre construida": ocupantes actuales vs. `reserved_soldiers`.
- [ ] Definir representación del convoy como formación compacta: posición actual, arista/vértice, ruta activa, unidades vivas.

### Fase 1 - Economía

- [ ] Crear/ubicar gestor económico (`EconomyManager` o nombre acordado) coherente con `tests/test_budget.py`.
- [ ] Comprar soldados en Base: validar tipo, costo, saldo disponible; no modificar estado si falla.
- [ ] Bloquear saldo negativo; distinguir disponible/reservado si se introduce reserva.
- [ ] Acreditar recompensa por baja una sola vez por máquina.
- [ ] Exponer API de compra compatible con orquestador.

### Fase 2 - Peligro dinámico

- [ ] Implementar alcance efectivo: `Ref = Rbase * (1 + beta * z)`.
- [ ] Evaluar cada `EdgeM` en inicio, punto medio y final.
- [ ] Calcular `D(q) = sum(ds * fs)` para soldados que alcanzan `q`.
- [ ] Aplicar regla de artillero en estimación: cuenta una sola vez por soldado, aunque en combate real sea área.
- [ ] Calcular `P(e) = promedio(D(q_inicio, q_medio, q_final)) * t(e)`.
- [ ] Usar solo torres con `is_built == True` y soldados efectivamente estacionados.

### Fase 3 - Navegación reactiva del convoy

- [ ] Calcular tiempo de corredor: `t(e) = length / speed`.
- [ ] Calcular peso dinámico: `w(e) = t(e) + alpha * P(e)`.
- [ ] Ejecutar Dijkstra en cada intersección sobre `G_M`.
- [ ] Tomar solo el primer corredor de la ruta seleccionada; no cambiar dirección a mitad de corredor.
- [ ] Restricción de retroceso: si el primer paso regresa al vértice inmediatamente anterior, buscar alternativa con primer movimiento diferente; usar alternativa de menor costo si existe, si no permitir retroceso.
- [ ] Definir comportamiento cuando no hay ruta: reportar estado bloqueado/derrota según reglas de simulación.

### Fase 4 - Combate

- [ ] Implementar tick de combate determinista por segundo de simulación.
- [ ] Soldado ataca desde el siguiente instante de actualización tras llegar a torre.
- [ ] INFANTRY/SNIPER: objetivo = máquina viva con menor resistencia actual; empate por ID.
- [ ] ARTILLERY: daño a todas las máquinas vivas en alcance.
- [ ] Una máquina eliminada no recibe nuevos ataques ni genera nuevas recompensas.
- [ ] Acreditar recompensa al presupuesto en el mismo flujo controlado por economía.

### Fase 5 - Integración y validación

- [ ] Cubrir casos límite con pruebas unitarias.
- [ ] Validar integración con `ScenarioLoader`/`Scenery` cuando los contratos estén estables.
- [ ] Documentar decisiones abiertas y desviaciones respecto al PDF/código.

## Dependencias con otros integrantes

| Dependencia | Integrante | Impacto en Integrante 2 |
|---|---|---|
| `GraphM` navegable, vértices/aristas consistentes | Integrante 1 / base común | Dijkstra y movimiento del convoy. |
| Torres seleccionadas y `is_built` | Integrante 1 | Peligro y elegibilidad de ataque. |
| Desplazamiento terrestre y ocupación real de torres | Integrante 1 | Saber qué soldados están estacionados y disponibles para atacar. |
| `step_second()` / reloj lógico / cola de eventos | Integrante 3 | Cuándo ejecutar `resolve_combat_tick` y recálculos. |
| API de snapshot/log | Integrante 3 | Exponer resultados de combate, rutas y economía. |

## Criterio de terminado (DoD)

- Reglas de secciones 5, 6 y 10 cubiertas por código y pruebas.
- Sin saldo negativo, sin doble recompensa, sin atacar en tránsito.
- Dijkstra reactivo respeta peso dinámico y regla de retroceso.
- Contratos documentados y diferencias con el código actual explícitas.
