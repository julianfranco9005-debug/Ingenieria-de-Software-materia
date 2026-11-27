from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class VehiculoIn(BaseModel):
    placa: str = Field(min_length=1)
    color: str
    modelo: int = Field(ge=1, le=9999)
    marca: str
    tipo: str
class VehiculoOut(VehiculoIn):
    id: int
    model_config = ConfigDict(from_attributes=True)

class CeldaIn(BaseModel):
    codigo: str
    tipo: str
class CeldaOut(CeldaIn):
    id: int
    model_config = ConfigDict(from_attributes=True)

class OperadorIn(BaseModel):
    nombre: str
    telefono: str
class OperadorOut(OperadorIn):
    id: int
    model_config = ConfigDict(from_attributes=True)

class EntradaIn(BaseModel):
    vehiculo_id: int
    celda_id: int
    operador_entrada_id: int
class SalidaIn(BaseModel):
    operador_salida_id: int
class EstanciaOut(BaseModel):
    id: int
    vehiculo_id: int
    celda_id: int
    entrada: datetime
    salida: datetime | None
    operador_entrada_id: int
    operador_salida_id: int | None
    model_config = ConfigDict(from_attributes=True)
