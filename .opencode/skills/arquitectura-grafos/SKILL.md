---
name: arquitectura-grafos
description: Orientación para entender y extender la arquitectura de grafos y modelos del proyecto.
---

# Arquitectura de grafos y modelos

Activa estas pautas al trabajar con las estructuras del dominio o con algoritmos de grafos.

## Contexto conocido

- El repositorio separa modelos en `src/models/` y lógica de carga en `src/controllers/`.
- El README describe dos grafos: `G_E`, asociado al entorno, y `G_M`, asociado al movimiento de máquinas.
- Los modelos actuales incluyen `GraphE`, `GraphM`, `VertexE`, `VertexM`, `Edge`, `EdgeM`, `Road`, `Bridge` y entidades como `Base`, `Tower`, `Heliport` y `Machine`.
- `VertexE` y `VertexM` mantienen listas de aristas; confirma en el código si cada grafo es dirigido o no antes de aplicar un algoritmo.

## Forma de trabajo

1. Revisa las definiciones y usos reales de las clases implicadas.
2. Identifica la representación de vértices, aristas, pesos y adyacencias antes de escoger el algoritmo.
3. Conserva los invariantes y contratos existentes; no dupliques información de adyacencia sin comprobar el patrón actual.
4. Considera grafos vacíos, vértices aislados, referencias inválidas y ciclos si son relevantes para el requisito.
5. Explica complejidad temporal y espacial cuando la solicitud implique elegir o implementar un algoritmo.

No presupongas que las firmas del cargador coinciden con los constructores actuales: verifica ambos lados y reporta incompatibilidades en vez de ocultarlas con adaptaciones improvisadas.
