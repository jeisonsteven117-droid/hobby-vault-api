# Contratos API REST (Contract-First) — 39 Historias de Usuario

Este documento define el **contrato formal** para las **39 Historias de Usuario** de **Hobby Vault Backend API**: endpoint, estructura JSON estándar de entrada/salida, códigos HTTP exactos y respuesta esperada del servidor por cada Criterio de Aceptación (CA).

## Envelope JSON Estándar

Todas las respuestas siguen el contrato uniforme:

```json
{
  "success": true,
  "message": "Mensaje descriptivo en español (<= 200 caracteres).",
  "data": {}
}
```

Ante error (`400`, `401`, `403`, `404`, `405`, `409`, `503`), el servidor responde con `success: false`, el mensaje específico del motivo de rechazo y `data: []` o `null` (sin aplicar cambios parciales).

---

## HU-001 — Registro de productos (MOD-01 · RN-02)

- **Endpoint(s):** `POST /api/v1/productos`
- **Precondición / dependencias:** Ninguno.
- **Suite `pytest`:** `tests/test_hu001_*.py`

### Ejemplo de Request JSON
```json
{"codigo": "SKU-DEMO-01", "categoria": "juegos_mesa", "caracteristicas": {"nombre": "Catan", "precio": 180000}, "estado": "activo"}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Creación exitosa)** | `{"codigo": "SKU-DEMO-01", "categoria": "juegos_mesa", "caracteristicas": {"nombre": "Catan", "precio": 180000}, "estado": "activo"}` |
| **CA2 (409 — Código duplicado RN-02)** | `Enviar exactamente el mismo JSON anterior una segunda vez -> 409 Conflict.` |
| **CA3/CA4 (400 — Campos faltantes / inválidos)** | `{}` |

---

## HU-002 — Consulta de catálogo (MOD-01)

- **Endpoint(s):** `GET /api/v1/products`
- **Precondición / dependencias:** Opcional: tener al menos 1 producto creado en HU-001.
- **Suite `pytest`:** `tests/test_hu002_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2 (200 — Listado y filtros)** | `GET /api/v1/products (opcional: ?categoria=juegos_mesa&page=1&limit=10)` |
| **CA3 (200 — Sin resultados)** | `GET /api/v1/products?categoria=inexistente -> 200 con lista vacía.` |
| **CA4 (400 — Parámetro inválido)** | `GET /api/v1/products?page=0 -> 400 Bad Request.` |

---

## HU-003 — Registro de inventario inicial (MOD-02 · RN-01)

- **Endpoint(s):** `POST /api/v1/inventory`
- **Precondición / dependencias:** Productos 1 y 2 y ubicaciones 1 y 2 ya vienen precargados en memoria.
- **Suite `pytest`:** `tests/test_hu003_*.py`

### Ejemplo de Request JSON
```json
{"product_id": 1, "location_id": 1, "quantity": 20}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Stock inicial)** | `{"product_id": 1, "location_id": 1, "quantity": 20}` |
| **CA2 (409 — Ya existe inventario)** | `Repetir el mismo JSON anterior -> 409 Conflict.` |
| **CA3 (400 — Cantidad negativa RN-01)** | `{"product_id": 2, "location_id": 1, "quantity": -5}` |
| **CA4 (404 — Producto/ubicación inexistente)** | `{"product_id": 999, "location_id": 1, "quantity": 10}` |

---

## HU-004 — Reserva temporal de inventario 15 min (MOD-02 · RN-01)

- **Endpoint(s):** `POST /api/v1/reservas/ · POST /api/v1/reservas/liberar-vencidas`
- **Precondición / dependencias:** PROD-001 tiene stock precargado en memoria.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu004_reservas.py -v`

### Ejemplo de Request JSON
```json
{"id_producto": "PROD-001", "cantidad": 2, "id_cliente": "CLI-001"}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Reserva exitosa 15 min)** | `{"id_producto": "PROD-001", "cantidad": 2, "id_cliente": "CLI-001"}` |
| **CA2 (409 — Stock insuficiente RN-01)** | `{"id_producto": "PROD-001", "cantidad": 9999, "id_cliente": "CLI-001"}` |
| **CA3 (200 — Liberación vencidas)** | `POST /api/v1/reservas/liberar-vencidas (además corre hilo automático cada 30s).` |
| **CA4 (400 — Cantidad <= 0)** | `{"id_producto": "PROD-001", "cantidad": 0, "id_cliente": "CLI-001"}` |

---

## HU-005 — Disponibilidad en tiempo real (MOD-02)

- **Endpoint(s):** `GET /api/v1/disponibilidad/{id_producto}`
- **Precondición / dependencias:** PROD-001 (con stock) y PROD-003 (stock 0) vienen precargados.
- **Suite `pytest`:** `tests/test_hu005_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Con stock disponible)** | `GET /api/v1/disponibilidad/PROD-001` |
| **CA2 (200 — Stock en cero)** | `GET /api/v1/disponibilidad/PROD-003 -> total_disponible: 0` |
| **CA3 (404 — Producto inexistente)** | `GET /api/v1/disponibilidad/NO-EXISTE` |

---

## HU-006 — Descuento atómico y movimientos inmutables (MOD-02 · RN-01)

- **Endpoint(s):** `POST /api/v1/inventario/descuentos · GET/POST /api/v1/inventario/movimientos`
- **Precondición / dependencias:** PROD-001 precargado en Bodega Virtual.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu006_inventario.py -v`

### Ejemplo de Request JSON
```json
{"id_venta": "V-001", "canal": "virtual", "lineas": [{"id_producto": "PROD-001", "ubicacion": "Bodega Virtual", "cantidad": 1}]}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA4 (200 — Descuento atómico)** | `{"id_venta": "V-001", "canal": "virtual", "lineas": [{"id_producto": "PROD-001", "ubicacion": "Bodega Virtual", "cantidad": 1}]}` |
| **CA5 (409 — Stock insuficiente RN-01)** | `Cambiar cantidad a 9999 -> 409 sin descontar ninguna línea.` |
| **CA8 (405 — Inmutabilidad)** | `No existen PUT/PATCH/DELETE sobre /api/v1/inventario/movimientos (405).` |
| **CA9 (200 — Consulta movimientos)** | `GET /api/v1/inventario/movimientos` |

---

## HU-007 — Registro de clientes (MOD-03 · RN-05)

- **Endpoint(s):** `POST /api/v1/clientes/`
- **Precondición / dependencias:** Ninguno. Guarda el id_usuario que devuelve para HU-028.
- **Suite `pytest`:** `tests/test_hu007_*.py`

### Ejemplo de Request JSON
```json
{"nombre": "Ana Demo", "correo": "ana.demo@hv.com", "contrasena": "Password123!"}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Registro seguro sin exponer clave)** | `{"nombre": "Ana Demo", "correo": "ana.demo@hv.com", "contrasena": "Password123!"}` |
| **CA2 (409 — Correo duplicado RN-05)** | `Repetir el mismo JSON anterior -> 409 Conflict.` |
| **CA3 (400 — Correo o clave inválida)** | `{"nombre": "Ana", "correo": "mal-correo", "contrasena": "123"}` |

---

## HU-008 — Inicio de sesión / Autenticación JWT (MOD-03)

- **Endpoint(s):** `POST /api/v1/auth/login`
- **Precondición / dependencias:** Haber registrado el cliente en HU-007. Copia data.token_acceso para HU-028.
- **Suite `pytest`:** `tests/test_hu008_*.py`

### Ejemplo de Request JSON
```json
{"correo": "ana.demo@hv.com", "contrasena": "Password123!"} -> devuelve token_acceso
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Login exitoso con JWT)** | `{"correo": "ana.demo@hv.com", "contrasena": "Password123!"} -> devuelve token_acceso` |
| **CA2 (401 — Contraseña incorrecta)** | `{"correo": "ana.demo@hv.com", "contrasena": "Incorrecta99!"}` |
| **CA3 (400 — Datos faltantes)** | `{}` |

---

## HU-009 — Gestión del carrito de compras (MOD-04)

- **Endpoint(s):** `POST /api/v1/carrito/productos · GET /api/v1/carrito/ · PATCH/DELETE /api/v1/carrito/productos/{id}`
- **Precondición / dependencias:** PROD-001 precargado.
- **Suite `pytest`:** `tests/test_hu009_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Agregar al carrito)** | `POST /api/v1/carrito/productos -> {"id_producto": "PROD-001", "cantidad": 2}` |
| **CA2 (200 — Consultar carrito)** | `GET /api/v1/carrito/` |
| **CA3 (200 — Actualizar / Eliminar)** | `PATCH /api/v1/carrito/productos/PROD-001 -> {"cantidad": 1} o DELETE /api/v1/carrito/productos/PROD-001` |
| **CA4 (400 — Cantidad inválida)** | `POST /api/v1/carrito/productos -> {"id_producto": "PROD-001", "cantidad": 0}` |

---

## HU-010 — Cálculo total de la orden y cupones (MOD-04)

- **Endpoint(s):** `POST /api/v1/ordenes · POST /api/v1/ordenes/{id_orden}/calcular-total`
- **Precondición / dependencias:** Paso previo: crear orden en POST /api/v1/ordenes y copiar data.id_orden.
- **Suite `pytest`:** `tests/test_hu010_*.py`

### Ejemplo de Request JSON
```json
{"id_cliente": "CLI-001", "productos": [{"id_producto": "PROD-001", "cantidad": 1, "precio_unitario": 50000}]}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **Paso previo (201 — Crear orden)** | `{"id_cliente": "CLI-001", "productos": [{"id_producto": "PROD-001", "cantidad": 1, "precio_unitario": 50000}]}` |
| **CA1/CA2 (200 — Total con IVA y envío)** | `POST /api/v1/ordenes/{id_orden}/calcular-total -> {"costo_envio": 10000}` |
| **CA7 (200 — Cupón mayor al total -> 0)** | `{"costo_envio": 10000, "codigo_cupon": "MEGA_BONO"} -> total: 0 (nunca negativo).` |
| **DoD (404 — Orden inexistente)** | `POST /api/v1/ordenes/ORD-NO-EXISTE/calcular-total` |

---

## HU-011 — Estados de la orden (MOD-04)

- **Endpoint(s):** `PATCH /api/v1/ordenes/{id_orden}/estado · GET /api/v1/ordenes/{id_orden}/eventos`
- **Precondición / dependencias:** Usar el id_orden creado en HU-010 (inicia en 'pendiente de pago').
- **Suite `pytest`:** `tests/test_hu011_*.py`

### Ejemplo de Request JSON
```json
{"origen": "Pagos", "evento": "pago aprobado"} -> estado pasa a "pagada".
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Transición válida a pagada)** | `{"origen": "Pagos", "evento": "pago aprobado"} -> estado pasa a "pagada".` |
| **CA2 (400 — Origen o evento inválido)** | `{"origen": "desconocido", "evento": "inventado"}` |
| **CA3 (409 — Transición no permitida)** | `Intentar pasar de 'pendiente de pago' directo a 'entregada' -> 409.` |
| **Auditoría (200 — Historial eventos)** | `GET /api/v1/ordenes/{id_orden}/eventos` |

---

## HU-012 — Búsqueda y registro de venta POS (MOD-04)

- **Endpoint(s):** `GET /api/v1/pos/products/search · POST /api/v1/pos/sales`
- **Precondición / dependencias:** Caja 1 abierta y códigos 7701234567890 / ABC123 precargados. Copia data.id para HU-013/031.
- **Suite `pytest`:** `tests/test_hu012_*.py`

### Ejemplo de Request JSON
```json
{"cash_register_id": 1, "products": [{"product_code": "7701234567890", "quantity": 2}], "payment_method": "efectivo"}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Buscar por código barras)** | `GET /api/v1/pos/products/search?barcode=7701234567890` |
| **CA2 (404 — Código no existe)** | `GET /api/v1/pos/products/search?barcode=000000` |
| **CA3 (201 — Registrar venta POS)** | `{"cash_register_id": 1, "products": [{"product_code": "7701234567890", "quantity": 2}], "payment_method": "efectivo"}` |
| **CA4 (400 — Caja cerrada)** | `Cambiar cash_register_id a 2 (cerrada en seed) -> 400.` |

---

## HU-013 — Comprobante de venta POS (MOD-04)

- **Endpoint(s):** `POST /api/v1/pos/sales/{sale_id}/receipt`
- **Precondición / dependencias:** Usar sale_id=1 creado en HU-012.
- **Suite `pytest`:** `tests/test_hu013_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Generar comprobante)** | `POST /api/v1/pos/sales/1/receipt -> devuelve receipt_number CMP-000001 y UUID.` |
| **CA2 (400 — Comprobante duplicado)** | `Ejecutar POST /api/v1/pos/sales/1/receipt otra vez -> 400 ya tiene comprobante.` |
| **CA3 (404 — Venta no existe)** | `POST /api/v1/pos/sales/999/receipt -> 404.` |

---

## HU-014 — Inicio de pago (MOD-05)

- **Endpoint(s):** `POST /api/v1/pagos/iniciar`
- **Precondición / dependencias:** Crear orden nueva en HU-010 (copiar id_orden y monto exacto).
- **Suite `pytest`:** `tests/test_hu014_*.py`

### Ejemplo de Request JSON
```json
{"id_orden": "{id_orden}", "monto": 100000, "metodo_pago": "tarjeta_credito", "simular_timeout_pasarela": false}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Iniciar pago)** | `{"id_orden": "{id_orden}", "monto": 100000, "metodo_pago": "tarjeta_credito", "simular_timeout_pasarela": false}` |
| **CA3 (503 — Timeout pasarela)** | `Cambiar "simular_timeout_pasarela": true -> 503 Service Unavailable.` |
| **CA4 (400 — Monto inválido / distinto)** | `{"id_orden": "{id_orden}", "monto": -10, "metodo_pago": "tarjeta_credito"}` |

---

## HU-015 — Confirmación de pago con firma e idempotencia (MOD-05)

- **Endpoint(s):** `POST /api/v1/pagos/confirmar · GET /api/v1/pagos/duplicados`
- **Precondición / dependencias:** Haber iniciado pago en HU-014.
- **Suite `pytest`:** `tests/test_hu015_*.py`

### Ejemplo de Request JSON
```json
{"firma": "FIRMA-FALSA", "id_transaccion": "TX-1", "id_orden": "ORD-1", "estado": "aprobado", "monto": 100000}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA4 (400/401 — Firma inválida)** | `{"firma": "FIRMA-FALSA", "id_transaccion": "TX-1", "id_orden": "ORD-1", "estado": "aprobado", "monto": 100000}` |
| **CA1/CA2/CA3 (200 — Firma válida e idempotencia)** | `Enviar firma HMAC válida con el id_transaccion del Paso HU-014; al repetirla registra duplicado en GET /api/v1/pagos/duplicados.` |

---

## HU-016 — Facturación electrónica DIAN (MOD-05)

- **Endpoint(s):** `POST /api/v1/invoices · POST /api/v1/invoices/{invoice_id}/send`
- **Precondición / dependencias:** Repositorio de ventas inicia vacío en Swagger -> CA1–CA3, CA5–CA8 y 503 se muestran con pytest.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu016_invoice.py -v`

### Ejemplo de Request JSON
```json
{"sale_id": 999, "origin": "PAGOS", "issuer": {"nit": "901234567-8", "business_name": "HobbyVault S.A.S.", "tax_regime": "Responsable de IVA"}, "acquirer": {"document_type": "CC", "document_number": "1098765432", "full_name": "Carlos", "email": "c@test.com"}, "items": [{"product_id": 1, "product_name": "Dado", "quantity": 1, "unit_price": 10000, "tax_rate": 0.19}]}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA4 (404 — Venta no existe en Swagger)** | `{"sale_id": 999, "origin": "PAGOS", "issuer": {"nit": "901234567-8", "business_name": "HobbyVault S.A.S.", "tax_regime": "Responsable de IVA"}, "acquirer": {"document_type": "CC", "document_number": "1098765432", "full_name": "Carlos", "email": "c@test.com"}, "items": [{"product_id": 1, "product_name": "Dado", "quantity": 1, "unit_price": 10000, "tax_rate": 0.19}]}` |
| **DoD (400 — Payload vacío en Swagger)** | `{}` |
| **CA1–CA8 + 503 (PowerShell)** | `Ejecutar pytest tests/test_hu016_invoice.py -v -> 8 passed.` |

---

## HU-017 — Creación de eventos (MOD-06 · RN-04)

- **Endpoint(s):** `POST /api/v1/events`
- **Precondición / dependencias:** Ninguno. Copia data.id (event_id) para HU-018, HU-037 y HU-038.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu017_event.py -v`

### Ejemplo de Request JSON
```json
{"name": "Torneo Magic", "event_date": "2026-12-10T18:00:00Z", "max_capacity": 16, "registration_price": 20000}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Evento futuro válido)** | `{"name": "Torneo Magic", "event_date": "2026-12-10T18:00:00Z", "max_capacity": 16, "registration_price": 20000}` |
| **CA2 (400 — Fecha pasada)** | `{"name": "Pasado", "event_date": "2020-01-01T10:00:00Z", "max_capacity": 10, "registration_price": 0}` |
| **CA3 (400 — Capacidad <= 0 RN-04)** | `{"name": "Mal cupo", "event_date": "2026-12-10T18:00:00Z", "max_capacity": 0, "registration_price": 0}` |

---

## HU-018 — Inscripción a evento con pago y concurrencia (MOD-06 · RN-04)

- **Endpoint(s):** `POST /api/v1/enrollments · GET /api/v1/enrollments/availability/{event_id}`
- **Precondición / dependencias:** Usar event_id=1 creado en HU-017. Copia enrollment_id para HU-037.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu018_enrollment.py -v`

### Ejemplo de Request JSON
```json
{"event_id": 1, "client_id": 101, "payment_method": "PSE"} -> available_spots baja en 1.
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA5 (200 — Validar cupo)** | `GET /api/v1/enrollments/availability/1` |
| **CA1/CA2 (201 — Inscripción aprobada)** | `{"event_id": 1, "client_id": 101, "payment_method": "PSE"} -> available_spots baja en 1.` |
| **CA8 (404 — Evento no existe)** | `{"event_id": 9999, "client_id": 101, "payment_method": "PSE"}` |
| **CA4 Concurrencia + CA3/CA6/CA7** | `Ejecutar pytest tests/test_hu018_enrollment.py -v -> 8 passed.` |

---

## HU-019 — Consulta de tarifa de envío (MOD-07)

- **Endpoint(s):** `POST /api/v1/shipping/quote`
- **Precondición / dependencias:** Ninguno.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu019_shipping.py -v`

### Ejemplo de Request JSON
```json
{"weight_kg": 2.5, "dimensions": {"length_cm": 30, "width_cm": 20, "height_cm": 15}, "destination_municipality": "Bucaramanga"} -> 14000 COP Servientrega.
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2 (200 — Cotización COP)** | `{"weight_kg": 2.5, "dimensions": {"length_cm": 30, "width_cm": 20, "height_cm": 15}, "destination_municipality": "Bucaramanga"} -> 14000 COP Servientrega.` |
| **CA4 (400 — Valores <= 0)** | `{"weight_kg": 0, "dimensions": {"length_cm": 20, "width_cm": -5, "height_cm": 0}, "destination_municipality": "Cali"}` |
| **CA4 (400 — Payload vacío)** | `{}` |
| **CA3 (503 — Timeout > 10s)** | `Ejecutar pytest tests/test_hu019_shipping.py -v -> 5 passed.` |

---

## HU-020 — Despacho: selección de bodega y guía (MOD-07)

- **Endpoint(s):** `GET /api/v1/envios/{id_orden}/ubicaciones-disponibles · POST /ubicacion · POST /guia`
- **Precondición / dependencias:** Usar id_orden de HU-010 ya en estado 'pagada' (HU-011). Copia numero_guia para HU-021 y HU-039.
- **Suite `pytest`:** `tests/test_hu020_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Mejor bodega)** | `GET /api/v1/envios/{id_orden}/ubicaciones-disponibles` |
| **CA2 (200 — Confirmar ubicación)** | `POST /api/v1/envios/{id_orden}/ubicacion -> {"codigo_ubicacion": "BOD-01"}` |
| **CA4/CA5 (201 — Generar guía)** | `POST /api/v1/envios/{id_orden}/guia -> {"peso_kg": 1.5, "largo_cm": 20, "ancho_cm": 15, "alto_cm": 10, "destino": "Bucaramanga"}` |
| **CA6 (409 — Orden sin pagar o sin bodega)** | `Llamar /guia sobre orden aún en 'pendiente de pago' -> 409.` |

---

## HU-021 — Actualización de estado del envío (MOD-07)

- **Endpoint(s):** `PATCH /api/v1/envios/estado`
- **Precondición / dependencias:** Usar numero_guia generado en HU-020.
- **Suite `pytest`:** `tests/test_hu021_*.py`

### Ejemplo de Request JSON
```json
{"numero_guia": "{numero_guia}", "estado": "despachado"} -> actualiza envío y orden.
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2/CA3 (200 — Despachado/Entregado)** | `{"numero_guia": "{numero_guia}", "estado": "despachado"} -> actualiza envío y orden.` |
| **CA3 (200 — En tránsito)** | `{"numero_guia": "{numero_guia}", "estado": "en tránsito"} -> actualiza envío SIN cambiar estado de orden.` |
| **CA4 (400/404 — Guía o estado inválido)** | `{"numero_guia": "GUIA-NO-EXISTE", "estado": "despachado"}` |

---

## HU-022 — Características por categoría (MOD-01)

- **Endpoint(s):** `GET /api/v1/productos/{producto_id}/caracteristicas/categoria · POST /caracteristicas`
- **Precondición / dependencias:** Crear producto en HU-001 (copiar id) o correr pytest.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu022_caracteristicas_categoria.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Consultar características)** | `GET /api/v1/productos/1/caracteristicas/categoria` |
| **CA2 (200 — Asociar válidas)** | `POST /api/v1/productos/1/caracteristicas -> {"caracteristicas": {"jugadores": "2-4"}}` |
| **CA3 (400 — Característica ajena)** | `Enviar característica que no pertenece a la categoría -> 400.` |
| **CA4 (404 — Producto no existe)** | `GET /api/v1/productos/9999/caracteristicas/categoria` |

---

## HU-023 — Actualización de información del producto (MOD-01 · RN-02)

- **Endpoint(s):** `PATCH /api/v1/productos/{producto_id}`
- **Precondición / dependencias:** Crear 2 productos en HU-001 (copiar sus IDs).
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu023_actualizacion_producto.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Actualización parcial)** | `PATCH /api/v1/productos/1 -> {"estado": "inactivo"}` |
| **CA2 (409 — Código duplicado RN-02)** | `PATCH /api/v1/productos/1 -> {"codigo": "<codigo_del_producto_2>"} -> 409.` |
| **CA4 (404 — Producto no existe)** | `PATCH /api/v1/productos/9999 -> {"estado": "activo"}` |

---

## HU-024 — Gestión de imágenes de productos (MOD-01)

- **Endpoint(s):** `POST /api/v1/productos/{producto_id}/imagenes`
- **Precondición / dependencias:** Tener un producto creado en HU-001 y un archivo PNG/JPG <= 5 MB.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu024_imagenes_producto.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (201 — Imagen JPG/PNG/WEBP <= 5 MB)** | `Subir archivo PNG/JPG real en multipart/form-data -> devuelve image_id.` |
| **CA2 (400 — Formato falso o > 5 MB)** | `Subir un .txt renombrado a .jpg (valida bytes mágicos) -> 400.` |
| **CA3 (404 — Producto no existe)** | `POST /api/v1/productos/9999/imagenes` |

---

## HU-025 — Ajuste de inventario (MOD-02 · RN-01)

- **Endpoint(s):** `POST /api/v1/inventory/adjustments`
- **Precondición / dependencias:** Paso previo: POST /api/v1/inventory con {"product_id": 2, "location_id": 1, "quantity": 20}.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu025_ajuste_inventario.py -v`

### Ejemplo de Request JSON
```json
{"product_id": 2, "location_id": 1, "quantity": 5, "reason": "entrada"} -> quantity sube a 25.
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Ajuste válido)** | `{"product_id": 2, "location_id": 1, "quantity": 5, "reason": "entrada"} -> quantity sube a 25.` |
| **CA2 (400 — Motivo inválido)** | `{"product_id": 2, "location_id": 1, "quantity": 5, "reason": "regalo"}` |
| **CA3 (409 — Saldo negativo RN-01)** | `{"product_id": 2, "location_id": 1, "quantity": 9999, "reason": "pérdida"}` |
| **DoD (404 — Inventario inexistente)** | `{"product_id": 2, "location_id": 2, "quantity": 5, "reason": "entrada"}` |

---

## HU-026 — Alertas de inventario bajo (MOD-02)

- **Endpoint(s):** `PUT /api/v1/inventory/products/{id}/min-stock · POST /alerts/check · GET /alerts`
- **Precondición / dependencias:** Paso previo: POST /api/v1/inventory (prod 1 qty 4; prod 2 qty 0) y PUT min-stock=10 solo para prod 1.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu026_alertas_inventario.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA2/CA4 (200 — Genera alerta solo prod 1)** | `POST /api/v1/inventory/alerts/check?force=false -> checked_products: 1, alerta 'pendiente'.` |
| **CA1 (200 — Respeta 60 min)** | `Repetir check?force=false -> executed: false, checked_products: 0.` |
| **CA3 (200 — No duplica pendiente)** | `POST /api/v1/inventory/alerts/check?force=true -> generated_alerts: [].` |
| **Consulta (200) y 404** | `GET /api/v1/inventory/alerts?estado=pendiente · PUT /products/999/min-stock -> 404.` |

---

## HU-027 — Reintento de actualización de inventario (MOD-02 · RN-01)

- **Endpoint(s):** `POST /api/v1/inventario/reintentos`
- **Precondición / dependencias:** CA1–CA4 usan esperas de 30s (mostrarlos en pytest para no esperar 90s en vivo).
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu027_inventory_retry.py -v`

### Ejemplo de Request JSON
```json
{"operation_id": "OP-103", "sale_id": "VEN-103", "channel": "virtual", "lines": [{"product_id": "PROD-001", "location": "Bodega Virtual", "quantity": 999999}], "simulate_temporary_failures": 0}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA5 (200 — Regla RN-01 sin reintentos)** | `{"operation_id": "OP-103", "sale_id": "VEN-103", "channel": "virtual", "lines": [{"product_id": "PROD-001", "location": "Bodega Virtual", "quantity": 999999}], "simulate_temporary_failures": 0}` |
| **DoD (503 — Servicio no disponible)** | `{"sale_id": "VEN-104", "channel": "virtual", "lines": [{"product_id": "PROD-001", "location": "Bodega Virtual", "quantity": 1}], "service_unavailable": true}` |
| **DoD (400 — Payload vacío)** | `{}` |
| **CA1–CA4 (PowerShell)** | `Ejecutar pytest tests/test_hu027_inventory_retry.py -v -> 4 passed.` |

---

## HU-028 — Gestión de perfil (MOD-03 · RN-05)

- **Endpoint(s):** `GET /api/v1/clientes/{id_usuario}/perfil · PATCH /api/v1/clientes/{id_usuario}/perfil`
- **Precondición / dependencias:** Usar id_usuario (HU-007) y token_acceso JWT (HU-008) en botón Authorize / Bearer.
- **Suite `pytest`:** `tests/test_hu028_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Ver perfil sin contraseña)** | `GET /api/v1/clientes/{id_usuario}/perfil con Bearer token.` |
| **CA2/CA5 (403 — Perfil ajeno)** | `Consultar/editar otro id_usuario -> 403 Forbidden.` |
| **CA3 (401 — Sin token)** | `Llamar sin Authorization -> 401 Unauthorized.` |
| **CA4 (200 — Actualizar perfil)** | `PATCH /api/v1/clientes/{id_usuario}/perfil -> {"nombre": "Ana Editada"}` |

---

## HU-029 — Recuperación de contraseña (MOD-03)

- **Endpoint(s):** `POST /api/v1/auth/recuperar-contrasena`
- **Precondición / dependencias:** Ninguno (puedes usar el correo creado en HU-007).
- **Suite `pytest`:** `tests/test_hu029_*.py`

### Ejemplo de Request JSON
```json
{"correo": "ana.demo@hv.com"} -> genera código 30 min y loguea correo simulado.
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2 (200 — Cuenta existente)** | `{"correo": "ana.demo@hv.com"} -> genera código 30 min y loguea correo simulado.` |
| **CA3 (200 — Cuenta inexistente)** | `{"correo": "noexiste@hv.com"} -> mismo mensaje genérico 200 sin enviar correo.` |
| **CA4 (400 — Correo inválido/vacío)** | `{"correo": "invalido"}` |

---

## HU-030 — Gestión de roles y permisos (MOD-03)

- **Endpoint(s):** `PATCH /api/v1/auth/roles`
- **Precondición / dependencias:** Requiere JWT de administrador en Authorization para CA1/CA3/CA4.
- **Suite `pytest`:** `tests/test_hu030_*.py`

### Ejemplo de Request JSON
```json
{"id_usuario": "2", "nuevo_rol": "cajero"} sin Authorization -> 401.
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **DoD (401 — Sin token)** | `{"id_usuario": "2", "nuevo_rol": "cajero"} sin Authorization -> 401.` |
| **CA2 (403 — Rol cliente sin permiso)** | `Con token de cliente -> 403 Forbidden.` |
| **CA1 (200 — Admin asigna rol)** | `Con token admin: {"id_usuario": "2", "nuevo_rol": "cajero"} -> actualiza rol.` |
| **CA3 (400 — Rol inválido)** | `{"id_usuario": "2", "nuevo_rol": "superdios"} -> indica roles permitidos.` |

---

## HU-031 — Aplicación de descuentos en venta POS (MOD-04)

- **Endpoint(s):** `POST /api/v1/pos/sales/{sale_id}/discounts`
- **Precondición / dependencias:** Usar sale_id=1 creado en HU-012.
- **Suite `pytest`:** `tests/test_hu031_*.py`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1 (200 — Descuento vigente)** | `POST /api/v1/pos/sales/1/discounts -> {"discount_id": "<codigo_vigente>"}` |
| **CA2 (404 — Descuento inexistente)** | `POST /api/v1/pos/sales/1/discounts -> {"discount_id": "NO-EXISTE"} -> 404.` |
| **CA3 (409 — Descuento repetido)** | `Aplicar el mismo descuento vigente 2 veces a la misma venta -> 409.` |

---

## HU-032 — Cierre de caja (MOD-04)

- **Endpoint(s):** `POST /api/v1/pos/cash-registers/{cash_register_id}/close`
- **Precondición / dependencias:** Registrar 1–2 ventas en caja 1 con HU-012 (efectivo y tarjeta).
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu032_cierre_caja.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2/CA3 (201 — Cierre exitoso)** | `POST /api/v1/pos/cash-registers/1/close -> totales por medio de pago, general_total y status: 'cerrada'.` |
| **CA3 bloqueo (400 — Nueva venta)** | `Intentar POST /api/v1/pos/sales en caja 1 ya cerrada -> 400.` |
| **CA4 (409 — Caja ya cerrada)** | `Repetir POST /api/v1/pos/cash-registers/1/close -> 409.` |
| **DoD (404 — Caja inexistente)** | `POST /api/v1/pos/cash-registers/999/close -> 404.` |

---

## HU-033 — Registro de pagos rechazados (MOD-05)

- **Endpoint(s):** `POST /api/v1/payments/rejected`
- **Precondición / dependencias:** Repositorio de órdenes inicia vacío en Swagger -> CA1–CA3 se muestran en pytest.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu033_rejected_payment.py -v`

### Ejemplo de Request JSON
```json
{"order_id": 99999, "transaction_id": "TX-404"}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **DoD (404 — Orden no existe)** | `{"order_id": 99999, "transaction_id": "TX-404"}` |
| **DoD (400 — Payload vacío)** | `{}` |
| **CA1–CA3 (PowerShell)** | `Ejecutar pytest tests/test_hu033_rejected_payment.py -v -> 5 passed.` |

---

## HU-034 — Reembolso de pagos (MOD-05)

- **Endpoint(s):** `POST /api/v1/payments/refunds`
- **Precondición / dependencias:** Repositorio inicia vacío en Swagger y CA4 simula timeout > 10s -> mostrar CA1–CA4 en pytest.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu034_refund.py -v`

### Ejemplo de Request JSON
```json
{"order_id": 99999}
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **DoD (404 — Orden no existe)** | `{"order_id": 99999}` |
| **DoD (400 — Payload vacío)** | `{}` |
| **CA1–CA4 (PowerShell)** | `Ejecutar pytest tests/test_hu034_refund.py -v -> 4 passed.` |

---

## HU-035 — Registro y consulta fiscal de factura (MOD-05)

- **Endpoint(s):** `PATCH /api/v1/invoices/{id}/fiscal · GET /api/v1/invoices/by-order/{order_id}`
- **Precondición / dependencias:** Swagger omite header Authorization manual (OpenAPI 3.0) -> usar curl.exe para CA6/CA7 en vivo y pytest para CA1–CA7.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu035_fiscal_info.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA3 (404 Swagger — Factura no existe)** | `PATCH /api/v1/invoices/9999/fiscal -> {"fiscal_identifier": "CUFE-123", "validation_status": "aceptada"}` |
| **CA2 (400 Swagger — Vacío)** | `PATCH /api/v1/invoices/9999/fiscal -> {}` |
| **CA6 (404 curl.exe)** | `curl.exe -i -H "Authorization: Bearer client-1" -H "X-User-Role: administrador" http://127.0.0.1:8000/api/v1/invoices/by-order/99999` |
| **CA7 (403 curl.exe)** | `curl.exe -i -H "Authorization: Bearer client-1" -H "X-User-Role: cliente" http://127.0.0.1:8000/api/v1/invoices/by-order/99999` |

---

## HU-036 — Reintento de facturación (MOD-05)

- **Endpoint(s):** `POST /api/v1/invoices/{invoice_id}/retry`
- **Precondición / dependencias:** Repositorio de facturas inicia vacío en Swagger -> CA1–CA3, 409 y 503 se muestran en pytest.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu036_invoice_retry.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **DoD (404 Swagger — Factura no existe)** | `POST /api/v1/invoices/99999/retry -> 404.` |
| **CA1–CA3 + 409 + 503 (PowerShell)** | `Ejecutar pytest tests/test_hu036_invoice_retry.py -v -> 5 passed.` |

---

## HU-037 — Cancelación de inscripción a evento (MOD-06 · RN-04)

- **Endpoint(s):** `PATCH /api/v1/enrollments/{enrollment_id}/cancel`
- **Precondición / dependencias:** Swagger omite header Authorization manual (da 401). Para probar en vivo: crear evento (>24h) + inscripción (client_id=101) y usar curl.exe.
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu037_enrollment_cancel.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **DoD (401 Swagger)** | `PATCH /api/v1/enrollments/1/cancel sin Authorization -> 401.` |
| **CA1/CA2 (200 curl.exe)** | `curl.exe -i -X PATCH -H "Authorization: Bearer client-101" http://127.0.0.1:8000/api/v1/enrollments/1/cancel` |
| **CA4 (403 curl.exe — Otro cliente)** | `curl.exe -i -X PATCH -H "Authorization: Bearer client-999" http://127.0.0.1:8000/api/v1/enrollments/1/cancel` |
| **CA1–CA4 completos (PowerShell)** | `Ejecutar pytest tests/test_hu037_enrollment_cancel.py -v -> 7 passed.` |

---

## HU-038 — Recordatorio de eventos (MOD-06)

- **Endpoint(s):** `POST /api/v1/events/reminders/dispatch`
- **Precondición / dependencias:** Crear evento con fecha dentro de las próximas 24h (HU-017) e inscribir cliente (HU-018).
- **Suite `pytest`:** `.\venv\Scripts\python.exe -m pytest tests/test_hu038_reminder.py -v`

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2/CA3 (200 Swagger real)** | `POST /api/v1/events/reminders/dispatch -> {"force": false} -> evaluated_events_count: 1, result: "enviado".` |
| **CA4 + 1h + fallido + 503 (PowerShell)** | `Ejecutar pytest tests/test_hu038_reminder.py -v -> 6 passed.` |

---

## HU-039 — Registro de problemas de envío (MOD-07)

- **Endpoint(s):** `POST /api/v1/envios/problemas · GET /api/v1/envios/problemas`
- **Precondición / dependencias:** Usar numero_guia generado en HU-020.
- **Suite `pytest`:** `tests/test_hu039_*.py`

### Ejemplo de Request JSON
```json
{"numero_guia": "{numero_guia}", "tipo": "pérdida", "descripcion": "Paquete extraviado en tránsito", "operador": "Operador 1"} -> estado pasa a "con incidencia".
```

### Matriz de Contrato por CA (Código HTTP y Respuesta Esperada)

| Criterio / Código HTTP | Entrada / Acción y Respuesta Esperada del Servidor |
| :--- | :--- |
| **CA1/CA2/CA3 (201 — Incidencia pérdida/devolución)** | `{"numero_guia": "{numero_guia}", "tipo": "pérdida", "descripcion": "Paquete extraviado en tránsito", "operador": "Operador 1"} -> estado pasa a "con incidencia".` |
| **CA4 (400/404 — Guía o tipo inválido)** | `{"numero_guia": "GUIA-NO-EXISTE", "tipo": "robo", "descripcion": "Test", "operador": "Op 1"}` |
| **Consulta (200)** | `GET /api/v1/envios/problemas` |

---
