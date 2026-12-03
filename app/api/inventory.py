"""Inventory router (API-REST-02)."""

from functools import lru_cache
from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.domain.inventory import (
    ErrorResponse,
    InventoryAdjustmentCreate,
    InventoryAdjustmentResponse,
    InventoryCreate,
    InventoryResponse,
)
from app.domain.inventory_alert import (
    AlertCheckResultResponse,
    LowStockAlertResponse,
    MinStockConfigRequest,
    MinStockConfigResponse,
)
from app.repositories.inventory_alert_repository import InventoryAlertRepository
from app.repositories.inventory_repository import InventoryRepository
from app.services.inventory_alert_service import InventoryAlertService
from app.services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@lru_cache
def get_inventory_repository() -> InventoryRepository:
    """Single instance so in-memory data persists between requests."""
    return InventoryRepository()


@lru_cache
def get_inventory_alert_repository() -> InventoryAlertRepository:
    """Single instance so configured min stocks and alerts persist between requests."""
    return InventoryAlertRepository()


def get_inventory_service(
    repository: InventoryRepository = Depends(get_inventory_repository),
) -> InventoryService:
    return InventoryService(repository)


def get_inventory_alert_service(
    inventory_repo: InventoryRepository = Depends(get_inventory_repository),
    alert_repo: InventoryAlertRepository = Depends(get_inventory_alert_repository),
) -> InventoryAlertService:
    return InventoryAlertService(inventory_repo=inventory_repo, alert_repo=alert_repo)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Registrar inventario inicial de un producto en una ubicación (HU-003)",
    description=(
        "Registra la cantidad inicial (>= 0) de un producto en una bodega o tienda. "
        "Para ajustes posteriores usar POST /api/v1/inventory/adjustments (HU-025)."
    ),
    responses={
        201: {
            "description": "CA1 - Inventario inicial registrado exitosamente.",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Inventario inicial registrado exitosamente.",
                        "data": {"product_id": 1, "location_id": 1, "quantity": 25},
                    }
                }
            },
        },
        400: {
            "description": "CA3 - Cantidad inválida (negativa o no entera).",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "La cantidad es inválida: debe ser un número entero mayor o igual a 0.",
                        "data": [],
                    }
                }
            },
        },
        404: {
            "description": "CA4 - Producto o ubicación inexistente.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "El producto no existe.",
                        "data": [],
                    }
                }
            },
        },
        409: {
            "description": "CA2 - Ya existe inventario para este producto y ubicación.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Ya existe inventario para este producto en la ubicación; use el ajuste de inventario (HU-025).",
                        "data": [],
                    }
                }
            },
        },
    },
)
def register_initial_inventory(
    payload: InventoryCreate,
    service: InventoryService = Depends(get_inventory_service),
):
    resultado = service.register_initial_inventory(payload)
    return {
        "success": True,
        "message": "Inventario inicial registrado exitosamente.",
        "data": resultado.model_dump(),
    }


@router.post(
    "/adjustments",
    status_code=status.HTTP_200_OK,
    summary="Ajustar inventario de un producto en una ubicación (HU-025)",
    description=(
        "Aplica un ajuste de inventario con motivo válido (entrada, salida, "
        "conteo físico o pérdida), actualiza el stock y registra el movimiento (HU-006)."
    ),
    responses={
        200: {
            "description": "CA1 - Ajuste aplicado y movimiento registrado.",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Ajuste de inventario aplicado exitosamente.",
                        "data": {"product_id": 2, "location_id": 1, "quantity": 25},
                    }
                }
            },
        },
        400: {
            "description": "CA2 - Motivo faltante/inválido o cantidad inválida.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "El motivo es obligatorio y debe ser uno de: entrada, salida, conteo físico o pérdida.",
                        "data": [],
                    }
                }
            },
        },
        404: {
            "description": "Producto, ubicación o inventario no encontrado.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "No existe inventario registrado para este producto en la ubicación.",
                        "data": [],
                    }
                }
            },
        },
        409: {
            "description": "CA3 - Conflicto con RN-01: el ajuste dejaría saldo negativo.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Ajuste rechazado (RN-01): el inventario no puede quedar negativo. Cantidad actual: 50.",
                        "data": [],
                    }
                }
            },
        },
    },
)
def adjust_inventory(
    payload: InventoryAdjustmentCreate,
    service: InventoryService = Depends(get_inventory_service),
):
    resultado = service.adjust_inventory(payload)
    return {
        "success": True,
        "message": "Ajuste de inventario aplicado exitosamente.",
        "data": resultado.model_dump(),
    }


@router.put(
    "/products/{product_id}/min-stock",
    status_code=status.HTTP_200_OK,
    summary="Configurar stock mínimo de un producto (HU-026)",
    description=(
        "Define el stock mínimo (entero >= 0) de un producto para que sea "
        "evaluado en las revisiones periódicas de alertas de inventario bajo."
    ),
    responses={
        200: {
            "description": "Stock mínimo configurado exitosamente.",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Stock mínimo configurado exitosamente.",
                        "data": {"product_id": 1, "min_stock": 10},
                    }
                }
            },
        },
        400: {
            "description": "Stock mínimo inválido (negativo o no entero).",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "El stock mínimo es inválido: debe ser un entero mayor o igual a 0.",
                        "data": [],
                    }
                }
            },
        },
        404: {
            "description": "El producto no existe.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "El producto no existe.",
                        "data": [],
                    }
                }
            },
        },
    },
)
def configure_product_min_stock(
    product_id: int,
    payload: MinStockConfigRequest,
    service: InventoryAlertService = Depends(get_inventory_alert_service),
):
    resultado = service.configure_min_stock(product_id, payload.min_stock)
    return {
        "success": True,
        "message": "Stock mínimo configurado exitosamente.",
        "data": resultado.model_dump(),
    }


@router.post(
    "/alerts/check",
    status_code=status.HTTP_200_OK,
    summary="Ejecutar revisión de alertas de inventario bajo (HU-026)",
    description=(
        "Revisa los productos con stock mínimo configurado cada 60 minutos y "
        "genera alertas en estado 'pendiente' cuando la cantidad disponible es "
        "estrictamente menor al mínimo, evitando duplicados."
    ),
    responses={
        200: {
            "description": "Resultado de la revisión de inventario bajo (CA1-CA4).",
        },
    },
)
def check_low_stock_alerts(
    force: bool = Query(
        default=False,
        description="Si es true, fuerza la revisión sin esperar 60 minutos.",
    ),
    service: InventoryAlertService = Depends(get_inventory_alert_service),
):
    resultado = service.check_low_stock(force=force)
    return {
        "success": True,
        "message": "Revisión de alertas de inventario ejecutada exitosamente.",
        "data": resultado.model_dump(),
    }


@router.get(
    "/alerts",
    status_code=status.HTTP_200_OK,
    summary="Consultar alertas de inventario bajo (HU-026)",
    description="Lista las alertas de inventario bajo generadas para revisión del administrador.",
    responses={
        200: {
            "description": "Listado de alertas (puede ser vacío si no hay alertas).",
        },
    },
)
def list_low_stock_alerts(
    estado: Optional[str] = Query(
        default=None,
        description="Filtro opcional por estado de la alerta (ej. 'pendiente').",
    ),
    service: InventoryAlertService = Depends(get_inventory_alert_service),
):
    alertas = service.list_alerts(status=estado)
    return {
        "success": True,
        "message": "Alertas de inventario consultadas exitosamente.",
        "data": [a.model_dump() for a in alertas],
    }
