import datetime
import uuid
from typing import Optional

from pydantic import BaseModel


class Artifact(BaseModel):
    id: uuid.UUID
    model_id: uuid.UUID
    file_name: str
    object_key: str
    size: int
    created_at: Optional[datetime.datetime] = None
    is_active: bool = True
