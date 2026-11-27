---
name: reglas-dominio
description: Consulta y valida las reglas del dominio documentadas e implementadas en el proyecto.
---

# Reglas del dominio

Usa esta guía al analizar validaciones, entidades o comportamiento de escenarios.

## Reglas documentadas

El `README.md` describe, entre otros aspectos:

- Un escenario con secciones `parameters`, `graph_e`, `graph_m` y `convoy`.
- Vértices de `G_E` con tipos `base`, `tower_candidate`, `heliport` y `transit`.
- Aristas de `G_E` de tipo `road` o `bridge`.
- Vértices de `G_M` con una única entrada y una única salida, y corredores con longitud y velocidad positivas.
- Tipos de máquina `tank`, `truck` y `robot_soldier`.

Estas reglas son referencia documental, no prueba de que cada caso esté implementado.

## Al trabajar con una regla

1. Localiza su definición en el README y su validación o uso en el código.
2. Comprueba límites, valores permitidos, cardinalidades y referencias a otras entidades.
3. Si documentación y código difieren, describe ambos estados; no decidas silenciosamente cuál debe prevalecer.
4. Implementa solo la regla solicitada y añade pruebas para los casos válidos e inválidos afectados.
5. Conserva los nombres de dominio existentes salvo que el cambio requiera explícitamente modificarlos.
