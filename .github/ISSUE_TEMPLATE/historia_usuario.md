---
name: Historia de Usuario (Contract-First)
about: Plantilla estándar con contrato JSON, códigos HTTP exactos y mensajes esperados por cada CA
title: "[HU-XXX] Nombre de la funcionalidad"
labels: ["feature", "contract-first"]
---

## Descripción
- **Módulo:** MOD-XX
- **Regla de Negocio (RN):** RN-XX / No aplica
- **Endpoint(s):** `MÉTODO /api/v1/...`
- **Autenticación / Rol requerido:** Ninguna / Bearer JWT (`cliente` | `cajero` | `administrador`)

---

## Contrato JSON Esperado

### Request JSON (Ejemplo válido)
```json
{
  "campo_obligatorio": "valor"
}
```

### Response JSON Estándar — Éxito (`HTTP 200` / `201`)
```json
{
  "success": true,
  "message": "Operación completada exitosamente.",
  "data": {}
}
```

### Response JSON Estándar — Error (`HTTP 4xx` / `503`)
```json
{
  "success": false,
  "message": "Descripción clara del motivo de rechazo (<= 200 caracteres).",
  "data": []
}
```

---

## Criterios de Aceptación (Contrato por CA)

| Criterio | Escenario (Dado / Cuando) | Código HTTP | Mensaje / Respuesta Esperada del Servidor | Resultado |
| :---: | :--- | :---: | :--- | :---: |
| **CA1** | Caso exitoso principal | `200` / `201` | `"<Mensaje exacto de confirmación>"` + `success: true` | [ ] |
| **CA2** | Datos faltantes / formato inválido | `400` | `"Faltan campos obligatorios: ..."` / campo inválido | [ ] |
| **CA3** | Recurso inexistente | `404` | `"El recurso con ID X no existe."` | [ ] |
| **CA4** | Conflicto con regla de negocio | `409` | `"<Motivo exacto de la regla RN-XX>"` | [ ] |

---

## Evidencias de Pruebas Funcionales
- [ ] Captura `Server response` en Swagger UI (`/docs`) por cada CA aplicable.
- [ ] Ejecución de suite automatizada `pytest tests/test_huXXX_*.py -v` en verde.
