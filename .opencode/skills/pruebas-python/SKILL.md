---
name: pruebas-python
description: Pautas de pruebas Python para modelos, algoritmos de grafos y escenarios.
---

# Pruebas Python

Usa estas pautas al validar cambios en el proyecto.

- Inspecciona primero si ya hay una suite, configuración o convención de pruebas; no se encontró una carpeta de pruebas en el inventario inicial del repositorio.
- Elige el runner existente. Si no hay uno, usa la alternativa estándar más simple que cubra el requisito y evita introducir dependencias sin motivo.
- Prioriza pruebas pequeñas sobre los contratos públicos: construcción de modelos, operaciones de grafo o carga de escenarios, según el cambio.
- Para algoritmos, comprueba resultados y casos límite relevantes (por ejemplo, grafo vacío o vértices desconectados), no detalles internos de implementación.
- Para errores de entrada, comprueba el tipo o mensaje de error esperado cuando forme parte del contrato.
- Ejecuta las pruebas afectadas y reporta claramente cualquier limitación o fallo preexistente.
