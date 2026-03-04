import datetime
import uuid
from typing import Any, Dict, Optional

from pydantic import BaseModel


class Model(BaseModel):
    id: uuid.UUID
    name: str
    version: str
    team: str
    type: str
    description: Optional[str] = None
    status: str = "development"
    tag: Optional[str] = None
    extension: str
    metadata: Optional[str] = None
    created_at: Optional[datetime.datetime] = None
    updated_at: Optional[datetime.datetime] = None
    is_active: bool = True
