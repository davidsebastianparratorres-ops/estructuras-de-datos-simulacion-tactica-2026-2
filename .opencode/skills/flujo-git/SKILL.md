---
name: flujo-git
description: Flujo de trabajo Git del proyecto - ramas por historia, mensajes de commit y revisión obligatoria antes de hacer commit y push. Úsala al crear ramas, hacer commits o hacer push.
---

# Flujo de Git

Convenciones de trabajo para este repositorio Python de estructuras de datos y grafos.

## Ramas

- `main`: rama estable del proyecto.
- Crear ramas desde `main`, una por historia, módulo o tema:
  - `feature/<modulo-o-tema>` para funcionalidad nueva.
  - `fix/<tema>` para correcciones.
  - `refactor/<tema>` para refactors.
  - `test/<tema>` para pruebas.
  - `docs/<tema>` para documentación.
  - `chore/ia-<descripcion>` para cambios de configuración de IA (`AGENTS.md`, `.opencode/`).
- Si una historia toca varios módulos, usar el nombre de la historia: `feature/<id-o-nombre-historia>`.

## Commits

Usar Conventional Commits: `<tipo>(<scope>): <descripción>`.

- Tipos: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`.
- Scope: módulo o área afectada, por ejemplo `models`, `controllers`, `scenarios`, `tests`, `docs`, `budget`.
- Descripción breve, en inglés, modo imperativo, sin punto final y de ~72 caracteres máximo.
- Solo la línea de título: sin cuerpo, viñetas ni explicaciones extra. El detalle va en la historia o en el PR.
- También aplica a merges: `merge: <origen> into <destino>`.
- Commits pequeños; no mezclar dos historias o temas en un mismo commit.

Ejemplos: `feat(models): add budget validation`, `test(budget): cover insufficient funds case`.

**Autoría:** los commits son del integrante que los hace. Ningún agente se agrega como coautor ni deja firma: nada de `Co-Authored-By:`, "Generated with…", "🤖" ni enlaces a herramientas de IA en el mensaje.

## Archivos compartidos

Antes de modificar archivos compartidos o sensibles, avisar al grupo y separar los cambios en commits claros. Tener especial cuidado con:

- `README.md`, `requeriments.txt`, `.gitignore`.
- Modelos base o compartidos en `src/models/` (por ejemplo `Scenery.py`, `GraphE.py`, `GraphM.py`, vértices/aristas base).
- `src/controllers/ScenarioLoader.py` y otros puntos de integración.
- Configuración de IA en `.opencode/`.

## Antes de hacer commit y push

El agente **nunca** hace commit ni push por su cuenta. Primero:

1. Muestra la lista de archivos que se van a incluir y un resumen de los cambios.
2. Verifica que el código compile/syntax-check: `python -m compileall src tests`.
3. Ejecuta las pruebas afectadas; si aplica, la suite de `tests/`: `python -m unittest discover -s tests -p "test_*.py"`. Reporta el resultado.
4. Confirma que no se incluyen `venv/`, `__pycache__/`, `*.pyc`, `.env`, credenciales, tokens ni artefactos locales.
5. Propone el mensaje de commit siguiendo el formato de arriba.
6. **Espera la aprobación del integrante** antes de hacer el commit, y otra vez antes del push.

Si algo de los puntos 2 a 4 falla, lo reporta y no continúa.

## Prohibido

- Commitear `.env`, credenciales, tokens o artefactos generados/locales.
- Hacer commit, push, amend, rebase o cambio de rama sin solicitud/aprobación explícita.
- Agregar coautoría, firmas o marcas de IA en commits.
- Mezclar cambios no relacionados en un mismo commit.