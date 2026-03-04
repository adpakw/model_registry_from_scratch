import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel


class ModelUpdate(BaseModel):
    name: Optional[str] = None
    version: Optional[str] = None
    team: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    tag: Optional[str] = None
    metadata: Optional[str] = None
    is_active: Optional[bool] = None


class ModelResponse(BaseModel):
    id: uuid.UUID
    name: str
    version: str
    team: str
    type: str
    description: Optional[str] = None
    status: str
    tag: Optional[str] = None
    extension: str
    metadata: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_active: bool


class ArtifactResponse(BaseModel):
    id: uuid.UUID
    model_id: uuid.UUID
    file_name: str
    object_key: str
    size: int
    created_at: Optional[datetime] = None
    is_active: bool
