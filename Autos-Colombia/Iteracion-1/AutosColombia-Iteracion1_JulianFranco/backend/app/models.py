from sqlalchemy import BigInteger, Integer, Text, ForeignKey, DateTime, CheckConstraint, UniqueConstraint, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Vehiculo(Base):
    __tablename__ = "vehiculo"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    placa: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    color: Mapped[str] = mapped_column(Text, nullable=False)
    modelo: Mapped[int] = mapped_column(Integer, nullable=False)
    marca: Mapped[str] = mapped_column(Text, nullable=False)
    tipo: Mapped[str] = mapped_column(Text, nullable=False)

class Celda(Base):
    __tablename__ = "celda"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    tipo: Mapped[str] = mapped_column(Text, nullable=False)

class Operador(Base):
    __tablename__ = "operador"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    telefono: Mapped[str] = mapped_column(Text, nullable=False)

class Estancia(Base):
    __tablename__ = "estancia"
    __table_args__ = (
        CheckConstraint("salida IS NULL OR salida >= entrada", name="ck_estancia_fechas"),
        CheckConstraint("(salida IS NULL) = (operador_salida_id IS NULL)", name="ck_estancia_salida_operador"),
        Index("ix_estancia_vehiculo_entrada", "vehiculo_id", "entrada"),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    vehiculo_id: Mapped[int] = mapped_column(ForeignKey("vehiculo.id", ondelete="RESTRICT"), nullable=False)
    celda_id: Mapped[int] = mapped_column(ForeignKey("celda.id", ondelete="RESTRICT"), nullable=False)
    entrada: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    salida: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    operador_entrada_id: Mapped[int] = mapped_column(ForeignKey("operador.id", ondelete="RESTRICT"), nullable=False)
    operador_salida_id: Mapped[int | None] = mapped_column(ForeignKey("operador.id", ondelete="RESTRICT"), nullable=True)
