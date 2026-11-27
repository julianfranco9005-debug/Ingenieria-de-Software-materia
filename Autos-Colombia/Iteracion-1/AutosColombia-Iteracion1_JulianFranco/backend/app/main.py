from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db
from . import models as m, schemas as s

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Autos Colombia - Iteración 1", version="1.0.0")

@app.get("/")
def inicio():
    return {"proyecto": "Autos Colombia", "iteracion": 1, "modulo": "Entrada y salida de vehículos"}

@app.post("/vehiculos", response_model=s.VehiculoOut)
def crear_vehiculo(data: s.VehiculoIn, db: Session = Depends(get_db)):
    if data.tipo.upper() not in {"MOTO", "AUTOMOVIL", "CAMIONETA"}:
        raise HTTPException(400, "Tipo de vehículo no válido")
    if db.scalar(select(m.Vehiculo).where(m.Vehiculo.placa == data.placa.strip().upper())):
        raise HTTPException(409, "La placa ya está registrada")
    obj = m.Vehiculo(**data.model_dump(exclude={"placa"}), placa=data.placa.strip().upper(), tipo=data.tipo.upper())
    db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/vehiculos", response_model=list[s.VehiculoOut])
def listar_vehiculos(db: Session = Depends(get_db)):
    return db.scalars(select(m.Vehiculo).order_by(m.Vehiculo.id)).all()

@app.get("/vehiculos/{placa}", response_model=s.VehiculoOut)
def consultar_vehiculo(placa: str, db: Session = Depends(get_db)):
    obj = db.scalar(select(m.Vehiculo).where(m.Vehiculo.placa == placa.upper()))
    if not obj: raise HTTPException(404, "Vehículo no encontrado")
    return obj

@app.put("/vehiculos/{vehiculo_id}", response_model=s.VehiculoOut)
def actualizar_vehiculo(vehiculo_id: int, data: s.VehiculoIn, db: Session = Depends(get_db)):
    obj = db.get(m.Vehiculo, vehiculo_id)
    if not obj: raise HTTPException(404, "Vehículo no encontrado")
    if data.tipo.upper() not in {"MOTO", "AUTOMOVIL", "CAMIONETA"}: raise HTTPException(400, "Tipo no válido")
    for k,v in data.model_dump().items(): setattr(obj,k,v)
    obj.placa = obj.placa.strip().upper(); obj.tipo = obj.tipo.upper()
    db.commit(); db.refresh(obj); return obj

@app.post("/celdas", response_model=s.CeldaOut)
def crear_celda(data: s.CeldaIn, db: Session = Depends(get_db)):
    obj=m.Celda(**data.model_dump()); db.add(obj)
    try: db.commit()
    except Exception: db.rollback(); raise HTTPException(409,"Código de celda duplicado o inválido")
    db.refresh(obj); return obj

@app.get("/celdas", response_model=list[s.CeldaOut])
def listar_celdas(db: Session = Depends(get_db)):
    return db.scalars(select(m.Celda).order_by(m.Celda.id)).all()

@app.post("/operadores", response_model=s.OperadorOut)
def crear_operador(data: s.OperadorIn, db: Session = Depends(get_db)):
    obj=m.Operador(**data.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/operadores", response_model=list[s.OperadorOut])
def listar_operadores(db: Session = Depends(get_db)):
    return db.scalars(select(m.Operador).order_by(m.Operador.id)).all()

@app.post("/estancias/entrada", response_model=s.EstanciaOut)
def registrar_entrada(data: s.EntradaIn, db: Session = Depends(get_db)):
    if not db.get(m.Vehiculo,data.vehiculo_id): raise HTTPException(404,"Vehículo no encontrado")
    if not db.get(m.Celda,data.celda_id): raise HTTPException(404,"Celda no encontrada")
    if not db.get(m.Operador,data.operador_entrada_id): raise HTTPException(404,"Operador no encontrado")
    abierta = db.scalar(select(m.Estancia).where((m.Estancia.vehiculo_id==data.vehiculo_id)&(m.Estancia.salida.is_(None))))
    if abierta: raise HTTPException(409,"El vehículo ya tiene una estancia activa")
    ocupada = db.scalar(select(m.Estancia).where((m.Estancia.celda_id==data.celda_id)&(m.Estancia.salida.is_(None))))
    if ocupada: raise HTTPException(409,"La celda está ocupada")
    obj=m.Estancia(**data.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.post("/estancias/{estancia_id}/salida", response_model=s.EstanciaOut)
def registrar_salida(estancia_id: int, data: s.SalidaIn, db: Session = Depends(get_db)):
    obj=db.get(m.Estancia,estancia_id)
    if not obj or obj.salida is not None: raise HTTPException(404,"No existe una estancia activa")
    if not db.get(m.Operador,data.operador_salida_id): raise HTTPException(404,"Operador no encontrado")
    obj.salida=datetime.now(timezone.utc); obj.operador_salida_id=data.operador_salida_id
    db.commit(); db.refresh(obj); return obj

@app.get("/vehiculos/{vehiculo_id}/estancias", response_model=list[s.EstanciaOut])
def historial(vehiculo_id: int, db: Session = Depends(get_db)):
    return db.scalars(select(m.Estancia).where(m.Estancia.vehiculo_id==vehiculo_id).order_by(m.Estancia.entrada.desc())).all()

@app.get("/celdas/disponibles", response_model=list[s.CeldaOut])
def celdas_disponibles(db: Session = Depends(get_db)):
    ocupadas=select(m.Estancia.celda_id).where(m.Estancia.salida.is_(None))
    return db.scalars(select(m.Celda).where(~m.Celda.id.in_(ocupadas))).all()
