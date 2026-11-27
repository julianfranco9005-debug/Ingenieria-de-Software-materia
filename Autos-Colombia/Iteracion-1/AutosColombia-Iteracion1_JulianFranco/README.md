# Autos Colombia — Iteración 1
Gestión de entrada y salida de vehículos.

## Alcance
Incluye vehículos, celdas, operadores y estancias (entradas/salidas).
No incluye pagos, contratos mensuales ni funcionalidades de Iteración 3.

## Tecnologías
- Backend: Python, FastAPI, SQLAlchemy
- Base de datos: PostgreSQL
- Frontend: carpeta reservada para la interfaz Angular de esta iteración

## Ejecutar backend
1. Crear entorno: `python -m venv .venv`
2. Activarlo en Windows: `.venv\\Scripts\\activate`
3. Instalar: `pip install -r backend/requirements.txt`
4. Copiar `backend/.env.example` a `backend/.env` y configurar `DATABASE_URL`.
5. Desde la carpeta `backend`: `uvicorn app.main:app --reload`
6. Abrir `http://127.0.0.1:8000/docs`

La base de datos PostgreSQL debe existir previamente. Las tablas se crean al iniciar la API en este scaffold.
