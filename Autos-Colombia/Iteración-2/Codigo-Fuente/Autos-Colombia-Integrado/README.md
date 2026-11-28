# Autos Colombia — proyecto integrado

Proyecto de desarrollo con tres módulos:
1. Gestión de entrada y salida de vehículos.
2. Gestión de usuarios y gestión de celdas.
3. Gestión de pagos.

## Requisitos
- Python 3.10 o superior.
- Visual Studio Code.

## Ejecutar en Windows PowerShell
Abre esta carpeta en VS Code y ejecuta:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Si PowerShell bloquea la activación:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Abre:
- API interactiva: http://127.0.0.1:8000/docs
- Estado: http://127.0.0.1:8000/health
- Interfaz web: abre `frontend/index.html` en el navegador.

La base SQLite `autos_colombia.db` se crea automáticamente en `backend`.

## Flujo mínimo para probar
1. Crear un usuario en `POST /usuarios`.
2. Crear un vehículo en `POST /vehiculos`.
3. Crear una celda en `POST /celdas`.
4. Registrar entrada en `POST /estancias/entrada`.
5. Registrar salida en `POST /estancias/{id}/salida`.
6. Crear un contrato/tarifa en `POST /contratos`.
7. Consultar el valor en `GET /pagos/liquidar/{estancia_id}`.
8. Registrar el pago en `POST /pagos`.

## Reglas de pagos incluidas
- Tarifa configurable por contrato (valor por hora).
- Periodo de gracia de cinco días para contratos, configurable en el contrato (por defecto 5).
- Métodos: EFECTIVO, TRANSFERENCIA, TARJETA_DEBITO, TARJETA_CREDITO.
- Modalidad: POSTPAGO o PREPAGO.
- Validación de estancia y registro de pagos.
- La liquidación calcula horas iniciadas y tarifa vigente del contrato asociado.

## Importante
Este ZIP es una base funcional de desarrollo, no una certificación de cumplimiento total de la rúbrica. No incluye autenticación real, pasarela bancaria, integración con datáfonos, migraciones Alembic, pruebas Playwright ni todos los documentos/diagramas/videos exigidos. Revisa esos entregables contra las instrucciones oficiales antes de entregar. La regla de cinco días se implementa como parámetro de gracia contractual; confirma con el profesor si se refiere a otra regla específica.
