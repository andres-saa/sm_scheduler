"""
Servidor FastAPI con scheduler: programa tareas por id para ejecutarlas en N minutos.
Ejemplo: GET /task/preparar_ordenes/30 → ejecuta preparar_ordenes en 30 minutos.
"""
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI, HTTPException

from tasks import TASK_REGISTRY, post_backend_ping, prepare_order, refresh_site_orders_cache, send_order

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    logger.info("Scheduler iniciado")
    # Refrescar caché de órdenes del sitio cada 30 minutos
    scheduler.add_job(
        refresh_site_orders_cache,
        "interval",
        minutes=30,
        id="refresh_site_orders_cache_interval",
        next_run_time=datetime.now(),  # primera ejecución al arrancar
    )
    logger.info("Job refresh_site_orders_cache programado cada 30 minutos")
    # POST a backend.salchimonster.com/ cada 10 minutos
    scheduler.add_job(
        post_backend_ping,
        "interval",
        minutes=10,
        id="post_backend_ping_interval",
        next_run_time=datetime.now(),
    )
    logger.info("Job post_backend_ping programado cada 10 minutos")
    yield
    scheduler.shutdown(wait=False)
    logger.info("Scheduler detenido")


app = FastAPI(title="Task Scheduler", lifespan=lifespan)


@app.get("/task/{task_id}/{minutes}")
def schedule_task(task_id: str, minutes: int):
    """
    Programa la tarea `task_id` para ejecutarse en `minutes` minutos.
    La tarea se ejecuta en segundo plano a la hora indicada.
    """
    if minutes < 0:
        raise HTTPException(status_code=400, detail="minutes debe ser >= 0")
    if task_id not in TASK_REGISTRY:
        raise HTTPException(
            status_code=404,
            detail=f"Tarea '{task_id}' no existe. Disponibles: {list(TASK_REGISTRY.keys())}",
        )

    fn = TASK_REGISTRY[task_id]
    run_at = datetime.now() + timedelta(minutes=minutes)
    job_id = f"{task_id}_{run_at.timestamp()}"

    scheduler.add_job(
        fn,
        "date",
        run_date=run_at,
        id=job_id,
    )

    return {
        "ok": True,
        "task_id": task_id,
        "minutes": minutes,
        "run_at": run_at.isoformat(),
        "job_id": job_id,
        "message": f"Tarea '{task_id}' programada para dentro de {minutes} minutos",
    }


@app.post("/order/{order_id}/prepare")
def schedule_order_prepare(order_id: str, minutes: int = 30):
    """
    Programa un prepare para la orden `order_id` dentro de `minutes` minutos.
    Cuando llegue la hora se llama a POST https://backend.salchimonster.com/order/{order_id}/prepare
    """
    if minutes < 0:
        raise HTTPException(status_code=400, detail="minutes debe ser >= 0")
    run_at = datetime.now() + timedelta(minutes=minutes)
    job_id = f"prepare_order_{order_id}_{run_at.timestamp()}"
    scheduler.add_job(
        lambda: prepare_order(order_id),
        "date",
        run_date=run_at,
        id=job_id,
    )
    return {
        "ok": True,
        "order_id": order_id,
        "minutes": minutes,
        "run_at": run_at.isoformat(),
        "job_id": job_id,
        "message": f"Prepare de orden '{order_id}' programado para dentro de {minutes} minutos",
    }


@app.post("/order/{order_id}/send")
def schedule_order_send(order_id: str, minutes: int = 60):
    """
    Programa un send para la orden `order_id` una hora (60 min) después.
    Cuando llegue la hora se llama a POST https://backend.salchimonster.com/order/{order_id}/send
    """
    if minutes < 0:
        raise HTTPException(status_code=400, detail="minutes debe ser >= 0")
    run_at = datetime.now() + timedelta(minutes=minutes)
    job_id = f"send_order_{order_id}_{run_at.timestamp()}"
    scheduler.add_job(
        lambda: send_order(order_id),
        "date",
        run_date=run_at,
        id=job_id,
    )
    return {
        "ok": True,
        "order_id": order_id,
        "minutes": minutes,
        "run_at": run_at.isoformat(),
        "job_id": job_id,
        "message": f"Send de orden '{order_id}' programado para dentro de {minutes} minutos",
    }


@app.get("/tasks")
def list_tasks():
    """Lista los ids de tareas disponibles."""
    return {"tasks": list(TASK_REGISTRY.keys())}


@app.get("/health")
def health():
    return {"status": "ok", "scheduler_running": scheduler.running}
