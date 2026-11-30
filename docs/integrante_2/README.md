# Integrante 2 - Backend

Documentos de trabajo para las responsabilidades del **Integrante 2** del reparto backend: **Convoy, Peligro, Combate y Economía** (PDF de reparto, puntos 5, 6 y 10; PDF del proyecto, secciones 5, 6 y 10).

## Alcance

- **Peligro dinámico**: calcular daño estimado al inicio, punto medio y final de cada `EdgeM` según el alcance efectivo de soldados estacionados en torres construidas (`is_built == True`).
- **Navegación reactiva del convoy**: Dijkstra dinámico sobre `G_M` con peso `w(e) = t(e) + alpha * P(e)`, recalculado en cada intersección (`VertexM`), evitando retroceso inmediato si existe ruta alternativa.
- **Motor de combate**: resolver ataques por segundo según `TypeSoldier`; INFANTRY/SNIPER priorizan máquina viva con menor resistencia actual y desempate por ID; ARTILLERY aplica daño en área a todas las unidades en rango.
- **Gestión económica**: controlar presupuesto disponible, compra de soldados en `Base`, bloquear saldo negativo y acreditar recompensa una sola vez por baja.

## Fuera de alcance directo

- Frontend/Pygame.
- MST, selección voraz de torres, navegación terrestre de soldados y puentes dinámicos como implementación principal (Integrantes 1 y 3), salvo contratos de integración.
- Reloj lógico/orquestador completo (Integrante 3), aunque el combate se expone como tick consumible por el orquestador.

## Documentos

| Archivo | Propósito |
|---|---|
| `plan-integrante-2.md` | Plan de ejecución, prioridades, dependencias y checklist. |
| `contratos-y-modelos.md` | Contratos esperados, reglas del dominio, mapeo a código actual y brechas. |
| `pruebas-y-riesgos.md` | Casos de prueba sugeridos, comandos y riesgos técnicos. |

## Fuentes revisadas

- `c:\Users\jazmi\Downloads\Reparto de backend y Pygame.pdf` - reparto del Integrante 2 y contrato entre módulos.
- `c:\Users\jazmi\Downloads\ProyectoGrafos.pdf` - secciones 5, 6, 10, 11 y reglas relevantes.
- Código actual: `src/models/`, `src/controllers/ScenarioLoader.py`, `tests/test_budget.py`, `README.md`.

## Estado rápido del código (observado)

- Existen modelos base: `Budget`, `Tower`, `Soldier`, `Machine`, `TypeSoldier`, `TypeMachine`, `EdgeM`, `GraphM`, `Scenery`, `Parameters`.
- No existen aún controladores/módulos esperados por pruebas o reparto: `EconomyManager`, cálculo de peligro, navegación reactiva del convoy, motor de combate.
- Hay incompatibilidades a resolver antes de implementar lógica: ver `contratos-y-modelos.md`.
