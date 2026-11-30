# Pruebas y riesgos - Integrante 2

## Estrategia de pruebas

- Usar `unittest` (estándar del repo; `tests/test_budget.py` ya existe).
- Priorizar pruebas unitarias deterministas sobre contratos públicos.
- Cubrir primero modelos/controladores de Integrante 2 antes de integración completa.
- Evitar depender de Pygame o del reloj real.

## Comandos útiles

```powershell
# Syntax check
python -m compileall src tests

# Suite actual
python -m unittest discover -s tests -p "test_*.py"

# Archivo puntual
python -m unittest tests.test_budget
```

## Casos de prueba sugeridos

### Economía

- [ ] Comprar soldado con saldo suficiente descuenta costo y crea/retorna soldado.
- [ ] Comprar soldado sin saldo suficiente no descuenta ni crea soldado.
- [ ] Compra nunca deja saldo negativo.
- [ ] Recompensa por máquina destruida incrementa presupuesto.
- [ ] Misma máquina no acredita recompensa dos veces.
- [ ] Presupuesto inicial desde escenario se respeta.

### Peligro

- [ ] `Ref = Rbase * (1 + beta * z)` con `beta=0` y con altura positiva.
- [ ] Soldado fuera de alcance en inicio/medio/final no aporta `D(q)`.
- [ ] Artillero cuenta una sola vez por soldado en estimación de peligro.
- [ ] `P(e)` usa promedio de inicio, punto medio y final multiplicado por `t(e)`.
- [ ] Torres no construidas (`is_built == False`) no aportan peligro.
- [ ] Soldados no estacionados/en tránsito no aportan peligro.

### Navegación reactiva del convoy

- [ ] Dijkstra sobre `G_M` elige ruta por menor `w(e)=t(e)+alpha*P(e)`.
- [ ] Con `alpha=0`, la ruta equivale a menor tiempo.
- [ ] Con peligro alto, la ruta puede evitar corredor más corto en tiempo.
- [ ] Al llegar a intersección, se recalculan pesos antes de elegir siguiente corredor.
- [ ] No cambia dirección a mitad de corredor.
- [ ] Retroceso inmediato: si existe alternativa con primer paso distinto, la usa.
- [ ] Retroceso inmediato: si no existe alternativa, permite retroceso.
- [ ] Sin ruta a salida, retorna estado/control de error definido.

### Combate

- [ ] Soldado ataca solo desde el siguiente instante tras llegar a torre.
- [ ] INFANTRY prioriza máquina viva con menor resistencia actual; empate por ID.
- [ ] SNIPER usa la misma regla de objetivo.
- [ ] ARTILLERY daña a todas las máquinas vivas en alcance.
- [ ] Máquina eliminada no recibe más ataques.
- [ ] Máquina eliminada genera una sola recompensa.
- [ ] Ataques y recompensas no se ejecutan sobre soldados en tránsito.

### Casos borde

- [ ] Grafo `G_M` vacío o sin salida alcanzable.
- [ ] Arista con `speed=0` o `length<=0`: definir validación/error, no dividir silenciosamente.
- [ ] Varias máquinas con misma resistencia: desempate por ID.
- [ ] Todas las máquinas muertas antes de tick: no falla.
- [ ] Sin soldados en torres construidas: `P(e)=0`.

## Riesgos técnicos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Enums inválidos (`enum` vs `Enum`) | Importes/fallos tempranos | Corregir antes de construir lógica. |
| `EdgeM.long` vs `length` | Cálculo de `t(e)` inconsistente con PDF/JSON | Normalizar nombre y adaptar loader/modelos. |
| `Machine.resistence` ambigua | Combate incorrecto | Separar resistencia máxima/actual o documentar contrato. |
| No existe `EconomyManager` | `tests/test_budget.py` importa clase ausente | Implementar módulo o ajustar pruebas solo si el equipo lo acuerda. |
| Ocupación de torre no modelada | Reglas de capacidad/ataque inconsistentes | Definir ocupantes, reservas y capacidad efectiva. |
| Dependencia con Integrante 3 | Difícil probar ticks reales | Diseñar métodos puros/deterministas que reciban tiempo/estado. |
| Contrato de loader inconsistente | Escenarios no cargan | Verificar `ScenarioLoader` contra README y modelos antes de integrar. |

## Definición de evidencia

Al terminar una implementación, reportar:

- Archivos creados/modificados.
- Pruebas ejecutadas y resultado.
- Casos del PDF cubiertos.
- Brechas o supuestos no confirmados.