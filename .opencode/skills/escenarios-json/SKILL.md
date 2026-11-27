---
name: escenarios-json
description: Guía para leer, validar y evolucionar el formato JSON de escenarios del proyecto.
---

# Escenarios JSON

Activa esta guía al modificar `ScenarioLoader` o el formato de entrada de escenarios.

## Estructura documentada

El README muestra las secciones superiores `parameters`, `graph_e`, `graph_m` y `convoy`. Los grafos contienen listas `vertices` y `edges`; las aristas hacen referencia a vértices por identificador. Los tipos y campos concretos dependen de la entidad.

## Procedimiento

- Lee el esquema del README y contrástalo con `src/controllers/ScenarioLoader.py` y los constructores de `src/models/`.
- Verifica campos requeridos, tipos, rangos, unicidad de IDs, referencias y cardinalidades antes de cambiar la carga.
- Mantén mensajes de error claros y evita que valores faltantes se conviertan en valores por defecto silenciosamente.
- Para cambios de esquema, actualiza la documentación relacionada y añade pruebas con JSON mínimo válido y entradas inválidas representativas.
- No renombres claves ni cambies compatibilidad hacia atrás sin que el requisito lo pida.

## Discrepancias a comprobar

El esquema documenta campos de parámetros que no aparecen en la clase `Parameters` actual. Además, compara los argumentos usados por `ScenarioLoader` con los campos y métodos disponibles en `GraphE` y `GraphM`. Trata estas diferencias como trabajo pendiente por confirmar, no como una invitación a corregirlas dentro de una solicitud no relacionada.
