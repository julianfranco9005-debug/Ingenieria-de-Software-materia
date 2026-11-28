from datetime import datetime
from math import ceil
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db
from . import models as m

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Autos Colombia API", version="2.0.0",
              description="Gestión de vehículos, usuarios, celdas, estancias y pagos.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

METODOS = {"EFECTIVO", "TRANSFERENCIA", "TARJETA_DEBITO", "TARJETA_CREDITO"}
MODALIDADES = {"POSTPAGO", "PREPAGO"}

class UsuarioIn(BaseModel):
    nombre: str
    identificacion: str
    correo: str
    telefono: str = ""
    rol: str = "OPERADOR"

class VehiculoIn(BaseModel):
    placa: str
    marca: str
    modelo: int
    color: str = ""
    tipo: str = "AUTOMOVIL"

class CeldaIn(BaseModel):
    codigo: str
    tipo: str = "AUTOMOVIL"
    estado: str = "DISPONIBLE"

class EntradaIn(BaseModel):
    placa: str
    celda_codigo: str
    operador_id: int

class OperadorIn(BaseModel):
    operador_id: int

class ContratoIn(BaseModel):
    codigo: str
    nombre_cliente: str
    tarifa_hora: float = Field(gt=0)
    dias_gracia: int = Field(default=5, ge=0)
    activo: bool = True

class PagoIn(BaseModel):
    estancia_id: int
    valor: float = Field(gt=0)
    metodo: str
    modalidad: str = "POSTPAGO"
    contrato_id: int | None = None

def rows(db, model):
    return db.scalars(select(model)).all()

@app.get("/")
def home():
    return {"proyecto": "Autos Colombia", "modulos": ["vehiculos", "usuarios y celdas", "estancias", "pagos"], "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/usuarios")
def crear_usuario(x: UsuarioIn, db: Session = Depends(get_db)):
    if db.scalar(select(m.Usuario).where(m.Usuario.identificacion == x.identificacion)):
        raise HTTPException(409, "La identificación ya está registrada")
    if db.scalar(select(m.Usuario).where(m.Usuario.correo == x.correo)):
        raise HTTPException(409, "El correo ya está registrado")
    obj = m.Usuario(**x.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@app.get("/usuarios")
def listar_usuarios(db: Session = Depends(get_db)):
    return rows(db, m.Usuario)

@app.post("/vehiculos")
def crear_vehiculo(x: VehiculoIn, db: Session = Depends(get_db)):
    data = x.model_dump(); data["placa"] = data["placa"].upper().strip()
    if db.scalar(select(m.Vehiculo).where(m.Vehiculo.placa == data["placa"])):
        raise HTTPException(409, "La placa ya está registrada")
    obj = m.Vehiculo(**data); db.add(obj); db.commit(); db.refresh(obj)
    return obj

@app.get("/vehiculos")
def listar_vehiculos(db: Session = Depends(get_db)):
    return rows(db, m.Vehiculo)

@app.post("/celdas")
def crear_celda(x: CeldaIn, db: Session = Depends(get_db)):
    if db.scalar(select(m.Celda).where(m.Celda.codigo == x.codigo)):
        raise HTTPException(409, "El código de celda ya existe")
    obj = m.Celda(**x.model_dump()); db.add(obj); db.commit(); db.refresh(obj)
    return obj

@app.get("/celdas")
def listar_celdas(db: Session = Depends(get_db)):
    return rows(db, m.Celda)

@app.post("/estancias/entrada")
def registrar_entrada(x: EntradaIn, db: Session = Depends(get_db)):
    placa = x.placa.upper().strip()
    v = db.scalar(select(m.Vehiculo).where(m.Vehiculo.placa == placa))
    c = db.scalar(select(m.Celda).where(m.Celda.codigo == x.celda_codigo))
    u = db.get(m.Usuario, x.operador_id)
    if not v: raise HTTPException(404, "Vehículo no registrado")
    if not c or c.estado != "DISPONIBLE": raise HTTPException(409, "Celda no disponible")
    if not u or not u.activo: raise HTTPException(403, "Operador inexistente o inactivo")
    if db.scalar(select(m.Estancia).where(m.Estancia.vehiculo_id == v.id, m.Estancia.estado == "ACTIVA")):
        raise HTTPException(409, "El vehículo ya tiene una estancia activa")
    estancia = m.Estancia(vehiculo_id=v.id, celda_id=c.id, operador_entrada_id=u.id)
    c.estado = "OCUPADA"; db.add(estancia); db.commit(); db.refresh(estancia)
    return estancia

@app.get("/estancias")
def listar_estancias(db: Session = Depends(get_db)):
    return rows(db, m.Estancia)

@app.post("/estancias/{estancia_id}/salida")
def registrar_salida(estancia_id: int, x: OperadorIn, db: Session = Depends(get_db)):
    e = db.get(m.Estancia, estancia_id); u = db.get(m.Usuario, x.operador_id)
    if not e or e.estado != "ACTIVA": raise HTTPException(404, "Estancia activa no encontrada")
    if not u or not u.activo: raise HTTPException(403, "Operador inexistente o inactivo")
    e.estado = "CERRADA"; e.salida = datetime.now(); e.operador_salida_id = u.id
    db.get(m.Celda, e.celda_id).estado = "DISPONIBLE"
    db.commit(); db.refresh(e)
    return e

@app.post("/contratos")
def crear_contrato(x: ContratoIn, db: Session = Depends(get_db)):
    if db.scalar(select(m.Contrato).where(m.Contrato.codigo == x.codigo)):
        raise HTTPException(409, "El código de contrato ya existe")
    obj = m.Contrato(**x.model_dump()); db.add(obj); db.commit(); db.refresh(obj)
    return obj

@app.get("/contratos")
def listar_contratos(db: Session = Depends(get_db)):
    return rows(db, m.Contrato)

@app.get("/pagos/liquidar/{estancia_id}")
def liquidar_pago(estancia_id: int, contrato_id: int | None = None, db: Session = Depends(get_db)):
    e = db.get(m.Estancia, estancia_id)
    if not e: raise HTTPException(404, "Estancia no encontrada")
    if e.estado != "CERRADA" or not e.salida: raise HTTPException(409, "La estancia debe estar cerrada para liquidar")
    contrato = db.get(m.Contrato, contrato_id) if contrato_id else None
    if contrato_id and (not contrato or not contrato.activo): raise HTTPException(404, "Contrato no encontrado o inactivo")
    horas = max(1, ceil((e.salida - e.entrada).total_seconds() / 3600))
    tarifa = contrato.tarifa_hora if contrato else 5000.0
    total = round(horas * tarifa, 2)
    return {"estancia_id": e.id, "horas_cobrables": horas, "tarifa_hora": tarifa,
            "contrato_id": contrato.id if contrato else None, "dias_gracia_contrato": contrato.dias_gracia if contrato else 5,
            "periodo_gracia_dias": contrato.dias_gracia if contrato else 5, "total": total,
            "nota": "La tarifa predeterminada de $5.000/hora se usa si no se selecciona contrato."}

@app.post("/pagos")
def crear_pago(x: PagoIn, db: Session = Depends(get_db)):
    e = db.get(m.Estancia, x.estancia_id)
    if not e: raise HTTPException(404, "Estancia no encontrada")
    if x.metodo not in METODOS: raise HTTPException(422, f"Método inválido. Use: {', '.join(sorted(METODOS))}")
    if x.modalidad not in MODALIDADES: raise HTTPException(422, "Modalidad debe ser POSTPAGO o PREPAGO")
    if x.modalidad == "POSTPAGO" and e.estado != "CERRADA":
        raise HTTPException(409, "El pago postpago requiere una estancia cerrada")
    if x.contrato_id:
        contrato = db.get(m.Contrato, x.contrato_id)
        if not contrato or not contrato.activo: raise HTTPException(404, "Contrato no encontrado o inactivo")
    obj = m.Pago(**x.model_dump()); db.add(obj); db.commit(); db.refresh(obj)
    return obj

@app.get("/pagos")
def listar_pagos(db: Session = Depends(get_db)):
    return rows(db, m.Pago)
