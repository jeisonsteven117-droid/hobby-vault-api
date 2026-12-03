# Hobby Vault — Backend API

![CI Tests](https://github.com/jeisonsteven117-droid/hobby-vault-api/actions/workflows/ci-tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-167%20passed%20(39%2F39%20HUs)-22C55E)

API REST omnicanal construida con **FastAPI** y **Clean Architecture** para la gestión integral de una tienda de coleccionismo y juegos de mesa (E-Commerce, Punto de Venta físico POS, inventario en tiempo real, pagos, facturación electrónica, eventos con control de cupo y logística de envíos).

---

## Aspectos Destacados
- **39 / 39 Historias de Usuario** implementadas en **7 módulos funcionales** (`72` operaciones REST en `/openapi.json`, `0` rutas duplicadas).
- **Contrato JSON unificado (API Envelope):** todas las respuestas siguen `{"success": bool, "message": str, "data": dict | list | null}` con mensajes en español (`<= 200` caracteres).
- **Seguridad y Swagger 100% operativo:** contraseñas con **SHA-256 (`hashlib`)**, autenticación **JWT (`PyJWT`)** y esquema **OpenAPI 3.0 `HTTPBearer`** (botón *Authorize* habilitado en todos los endpoints protegidos, incluidos `HU-035` y `HU-037`).
- **Cobertura automatizada total:** **39 archivos** en `tests/` (`167 passed, 0 failed` en ~1.7 s) validados automáticamente en **GitHub Actions CI**.
- **Documentación Contract-First:**
  - Especificación completa de contratos JSON, códigos HTTP y mensajes esperados por CA para las 39 HUs en [`docs/CONTRATOS_39_HUS.md`](docs/CONTRATOS_39_HUS.md).
  - Plantilla estándar de Issues en [`.github/ISSUE_TEMPLATE/historia_usuario.md`](.github/ISSUE_TEMPLATE/historia_usuario.md).

---

## Arquitectura (Clean Architecture)

```text
app/
├── api/            # Routers FastAPI (capa HTTP y documentación OpenAPI)
├── services/       # Lógica y reglas de negocio puras (RN-01 a RN-05)
├── repositories/   # Persistencia thread-safe en memoria (threading.Lock)
├── domain/         # Esquemas Pydantic v2 de entrada y salida
└── core/           # Errores centralizados, JWT, SHA-256 y gateways externos
tests/              # 39 archivos test_hu*.py (167 pruebas automatizadas)
docs/               # Contratos JSON y códigos/mensajes esperados (39 HUs)
```

---

## Los 7 Módulos Funcionales
1. **MOD-01 · Catálogo:** `HU-001`, `HU-002`, `HU-022`, `HU-023`, `HU-024`.
2. **MOD-02 · Inventario:** `HU-003`, `HU-004` (reservas 15 min + hilo expiración 30 s), `HU-005`, `HU-006` (descuento atómico + movimientos inmutables `405`), `HU-025`, `HU-026`, `HU-027`.
3. **MOD-03 · Clientes y Auth:** `HU-007`, `HU-008`, `HU-028`, `HU-029`, `HU-030`.
4. **MOD-04 · Ventas y POS:** `HU-009`, `HU-010`, `HU-011`, `HU-012`, `HU-013`, `HU-031`, `HU-032`.
5. **MOD-05 · Pagos y Facturación:** `HU-014`, `HU-015`, `HU-016`, `HU-033`, `HU-034`, `HU-035`, `HU-036`.
6. **MOD-06 · Eventos:** `HU-017`, `HU-018` (control de concurrencia `RN-04`), `HU-037`, `HU-038`.
7. **MOD-07 · Logística:** `HU-019`, `HU-020`, `HU-021`, `HU-039`.

---

## Arranque Rápido

```bash
# 1. Crear y activar entorno virtual
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Levantar servidor FastAPI (Swagger UI en http://127.0.0.1:8000/docs)
uvicorn main:app --host 127.0.0.1 --port 8000

# 4. Ejecutar las 167 pruebas automatizadas (39/39 HUs)
pytest -v
```
