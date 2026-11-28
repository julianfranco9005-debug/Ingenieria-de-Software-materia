from datetime import datetime
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    identificacion: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    correo: Mapped[str] = mapped_column(String(150), unique=True)
    telefono: Mapped[str] = mapped_column(String(40), default="")
    rol: Mapped[str] = mapped_column(String(30), default="OPERADOR")
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

class Vehiculo(Base):
    __tablename__ = "vehiculos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    placa: Mapped[str] = mapped_column(String(15), unique=True, index=True)
    marca: Mapped[str] = mapped_column(String(60))
    modelo: Mapped[int] = mapped_column(Integer)
    color: Mapped[str] = mapped_column(String(40), default="")
    tipo: Mapped[str] = mapped_column(String(30), default="AUTOMOVIL")

class Celda(Base):
    __tablename__ = "celdas"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    tipo: Mapped[str] = mapped_column(String(30), default="AUTOMOVIL")
    estado: Mapped[str] = mapped_column(String(30), default="DISPONIBLE")

class Estancia(Base):
    __tablename__ = "estancias"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vehiculo_id: Mapped[int] = mapped_column(ForeignKey("vehiculos.id"))
    celda_id: Mapped[int] = mapped_column(ForeignKey("celdas.id"))
    operador_entrada_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    operador_salida_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)
    entrada: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    salida: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    estado: Mapped[str] = mapped_column(String(20), default="ACTIVA")

class Contrato(Base):
    __tablename__ = "contratos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    nombre_cliente: Mapped[str] = mapped_column(String(120))
    tarifa_hora: Mapped[float] = mapped_column(Float)
    dias_gracia: Mapped[int] = mapped_column(Integer, default=5)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

class Pago(Base):
    __tablename__ = "pagos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    estancia_id: Mapped[int] = mapped_column(ForeignKey("estancias.id"), index=True)
    contrato_id: Mapped[int | None] = mapped_column(ForeignKey("contratos.id"), nullable=True)
    valor: Mapped[float] = mapped_column(Float)
    metodo: Mapped[str] = mapped_column(String(30))
    modalidad: Mapped[str] = mapped_column(String(30), default="POSTPAGO")
    fecha_pago: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    estado: Mapped[str] = mapped_column(String(20), default="PAGADO")
