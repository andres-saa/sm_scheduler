# Scheduler con FastAPI

Servidor que expone un endpoint para programar tareas definidas en el servidor y ejecutarlas en segundo plano a los N minutos indicados.

## Uso del endpoint

- **`GET /task/{task_id}/{minutes}`**  
  Programa la tarea `task_id` para que se ejecute en `minutes` minutos.

Ejemplos:

- `GET /task/preparar_ordenes/30` → ejecuta la función `preparar_ordenes` en 30 minutos.
- `GET /task/prepararL_ordeders/5` → mismo efecto (alias), en 5 minutos.
- `GET /task/enviar_reportes/0` → ejecuta `enviar_reportes` lo antes posible.

Otros endpoints:

- **`GET /tasks`** → lista los `task_id` disponibles.
- **`GET /health`** → estado del servidor y del scheduler.

## Cómo ejecutar

```bash
cd scheduler
pip install -r requirements.txt
uvicorn main:app --reload
```

Por defecto: `http://127.0.0.1:8000`. Documentación: `http://127.0.0.1:8000/docs`.

## Añadir nuevas tareas

1. En **`tasks.py`** define una función (sin argumentos).
2. Añádela al diccionario **`TASK_REGISTRY`** con el `task_id` que quieras usar en la URL.

Ejemplo:

```python
def mi_tarea() -> None:
    print("Hola")

TASK_REGISTRY: dict[str, Callable[[], None]] = {
    ...
    "mi_tarea": mi_tarea,
}
```

Luego podrás llamar a `GET /task/mi_tarea/10` para ejecutarla en 10 minutos.
