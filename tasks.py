"""
Tareas definidas en el servidor. Cada función es una tarea programable.
Registra aquí las funciones que quieras poder ejecutar vía el endpoint.
"""
import logging
from datetime import datetime
from typing import Callable

import httpx

logger = logging.getLogger(__name__)

REFRESH_SITE_ORDERS_CACHE_URL = "https://backend.salchimonster.com/refresh-site-orders-cache"
BACKEND_PING_URL = "https://backend.salchimonster.com/"
ORDER_PREPARE_URL_TEMPLATE = "https://backend.salchimonster.com/order/{order_id}/prepare"
ORDER_SEND_URL_TEMPLATE = "https://backend.salchimonster.com/order/{order_id}/send"


def prepare_order(order_id: str) -> None:
    """Hace POST a backend /order/{order_id}/prepare para marcar la orden como preparada."""
    url = ORDER_PREPARE_URL_TEMPLATE.format(order_id=order_id)
    logger.info(f"[prepare_order] order_id={order_id} a las {datetime.now().isoformat()}")
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.post(url)
            r.raise_for_status()
        logger.info(f"[prepare_order] order_id={order_id} OK status={r.status_code}")
    except Exception as e:
        logger.exception(f"[prepare_order] order_id={order_id} Error: {e}")


def send_order(order_id: str) -> None:
    """Hace POST a backend /order/{order_id}/send para enviar la orden."""
    url = ORDER_SEND_URL_TEMPLATE.format(order_id=order_id)
    logger.info(f"[send_order] order_id={order_id} a las {datetime.now().isoformat()}")
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.post(url)
            r.raise_for_status()
        logger.info(f"[send_order] order_id={order_id} OK status={r.status_code}")
    except Exception as e:
        logger.exception(f"[send_order] order_id={order_id} Error: {e}")


def post_backend_ping() -> None:
    """Hace POST a backend.salchimonster.com/ cada 10 minutos (keep-alive/ping)."""
    logger.info(f"[post_backend_ping] Ejecutado a las {datetime.now().isoformat()}")
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.post(BACKEND_PING_URL)
            r.raise_for_status()
        logger.info(f"[post_backend_ping] OK status={r.status_code}")
    except Exception as e:
        logger.exception(f"[post_backend_ping] Error: {e}")



def refresh_site_orders_cache() -> None:
    """Hace POST a backend para refrescar la caché de órdenes del sitio. Se ejecuta cada 30 min."""
    logger.info(f"[refresh_site_orders_cache] Ejecutado a las {datetime.now().isoformat()}")
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.post(REFRESH_SITE_ORDERS_CACHE_URL)
            r.raise_for_status()
        logger.info(f"[refresh_site_orders_cache] OK status={r.status_code}")
    except Exception as e:
        logger.exception(f"[refresh_site_orders_cache] Error: {e}")


def preparar_ordenes() -> None:
    """Ejemplo: prepara órdenes (reemplaza con tu lógica real)."""
    logger.info(f"[preparar_ordenes] Ejecutado a las {datetime.now().isoformat()}")
    # Aquí iría tu lógica: DB, APIs, etc.
    print("Preparar órdenes ejecutado")


def enviar_reportes() -> None:
    """Ejemplo: envía reportes."""
    logger.info(f"[enviar_reportes] Ejecutado a las {datetime.now().isoformat()}")
    print("Enviar reportes ejecutado")


def sincronizar_datos() -> None:
    """Ejemplo: sincroniza datos con otro sistema."""
    logger.info(f"[sincronizar_datos] Ejecutado a las {datetime.now().isoformat()}")
    print("Sincronizar datos ejecutado")


# Registro de tareas: id (slug para la URL) -> función
TASK_REGISTRY: dict[str, Callable[[], None]] = {
    "preparar_ordenes": preparar_ordenes,
    "prepararL_ordeders": preparar_ordenes,  # alias con el nombre que usaste
    "enviar_reportes": enviar_reportes,
    "sincronizar_datos": sincronizar_datos,
    "refresh_site_orders_cache": refresh_site_orders_cache,
}
