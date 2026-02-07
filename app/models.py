from pydantic import BaseModel, IPvAnyAddress, Field, ConfigDict
from typing import Optional
from enum import Enum

# 1. Define the Allowed States
class ServerState(str, Enum):
    ACTIVE = "active"
    OFFLINE = "offline"
    RETIRED = "retired"

class ServerBase(BaseModel):
    hostname: str = Field(..., min_length=1, description="Unique server hostname")
    ip_address: IPvAnyAddress = Field(..., description="Valid IPv4 or IPv6 address")
    state: ServerState = Field(default=ServerState.ACTIVE)

class ServerCreate(ServerBase):
    pass

class ServerUpdate(BaseModel):
    hostname: Optional[str] = Field(default=None, min_length=1)
    ip_address: Optional[IPvAnyAddress] = None
    state: Optional[ServerState] = None

class ServerResponse(ServerBase):
    id: int

    # Config to allow Pydantic to read from asyncpg Record objects (like dicts)
    model_config = ConfigDict(from_attributes=True)
