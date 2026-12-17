
# database/models.py

from datetime import date, datetime
from typing import Optional
from sqlmodel import SQLModel, Field


# 1. Machine Table
class Machine(SQLModel, table=True):
    __tablename__ = "machines"
    __table_args__ = {"extend_existing": True}

    id: Optional[int] = Field(default=None, primary_key=True)
    model_name: str
    location: Optional[str] = None
    install_date: Optional[date] = None


# 2. Sensor Logs Table
class SensorLog(SQLModel, table=True):
    __tablename__ = "sensor_logs"
    __table_args__ = {"extend_existing": True}

    id: Optional[int] = Field(default=None, primary_key=True)
    machine_id: int = Field(foreign_key="machines.id")
    timestamp: datetime = Field(default_factory=datetime.now)

    air_temp_k: float
    process_temp_k: float
    rpm: float
    torque_nm: float
    tool_wear_min: float
    target: int = 0
    failure_type: str = "Normal"


# 3. Machine Status
class MachineStatus(SQLModel):
    machine_id: int
    model_name: str
    status: str
    temperature: float
    timestamp: datetime
