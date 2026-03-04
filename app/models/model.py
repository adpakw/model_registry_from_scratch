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
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime.datetime] = None
    updated_at: Optional[datetime.datetime] = None
    is_active: bool = True
