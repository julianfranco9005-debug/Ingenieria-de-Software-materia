# Alcance funcional implementado

## Iteración 1 — Entrada y salida de vehículos
- Registro y consulta de vehículos.
- Registro de entrada validando vehículo, usuario activo y celda disponible.
- Registro de salida y liberación de la celda.
- Consulta de estancias.

## Iteración 2 — Usuarios y celdas
- Registro y consulta de usuarios.
- Roles almacenados como dato del usuario.
- Registro y consulta de celdas.
- Estados DISPONIBLE/OCUPADA administrados durante entrada y salida.

## Iteración 3 — Pagos
- Creación y consulta de contratos con tarifa por hora configurable.
- Liquidación de estancia cerrada.
- Registro de pago con método y modalidad.
- Métodos permitidos: EFECTIVO, TRANSFERENCIA, TARJETA_DEBITO, TARJETA_CREDITO.
- Modalidades POSTPAGO y PREPAGO.
- Días de gracia configurables por contrato, valor predeterminado 5.

## Pendiente de adaptar a la guía exacta
- Aclarar si los cinco días de gracia aplican al vencimiento de factura, a una estancia o a otra condición contractual.
- Autenticación y autorización efectiva por roles.
- Reglas completas de prepago (saldo, recargas, débitos y conciliación).
- Tests automatizados y migraciones.
- Evidencias, diagramas, mockups, documentos y video de cada actividad.
