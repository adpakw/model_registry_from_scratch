import json
import uuid
from typing import Any, Dict, List, Optional

from app.models.artifact import Artifact
from app.models.model import Model
from app.repositories.artifacts import ArtifactRepository
from app.repositories.models import ModelRepository
from app.repositories.storage import S3Repository


class ModelRegistryService:
    def __init__(self):
        self.model_repo = ModelRepository()
        self.artifact_repo = ArtifactRepository()
        self.storage_repo = S3Repository()

    async def list_models(self) -> List[Model]:
        return await self.model_repo.get_many()

    async def get_model(self, model_id: uuid.UUID) -> Model:
        return await self.model_repo.get(model_id)

    async def create_model(
        self,
        name: str,
        version: str,
        team: str,
        type: str,
        file_data: bytes,
        extension: str,
        description: Optional[str] = None,
        status: str = "development",
        tag: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        is_active: bool = True,
    ) -> Model:
        model_id = uuid.uuid4()
        model_metadata = metadata.copy() if metadata else {}
        model_metadata["extension"] = extension

        await self.storage_repo.upload_model(model_id, file_data, extension)

        try:
            model = await self.model_repo.create(
                id=model_id,
                name=name,
                version=version,
                team=team,
                type=type,
                description=description,
                status=status,
                tag=tag,
                metadata=model_metadata,
                is_active=is_active,
            )
        except Exception:
            await self.storage_repo.delete_model(model_id, extension)
            raise

        return model

    async def download_model(self, model_id: uuid.UUID) -> bytes:
        model = await self.model_repo.get(model_id)
        metadata = json.loads(model.metadata)
        extension = metadata["extension"]
        if not extension:
            raise ValueError(f"Model {model_id} has no extension in metadata")
        return await self.storage_repo.download_model(model_id, extension)

    async def update_model(
        self,
        model_id: uuid.UUID,
        **changes: Any,
    ) -> Model:
        return await self.model_repo.update(model_id, **changes)

    async def delete_model(self, model_id: uuid.UUID) -> Model:
        return await self.model_repo.update(model_id, is_active=False)

    async def add_artifact(
        self,
        model_id: uuid.UUID,
        file_name: str,
        file_data: bytes,
    ) -> Artifact:
        await self.model_repo.get(model_id)

        artifact_id = uuid.uuid4()
        key = await self.storage_repo.upload_artifact(
            model_id=model_id,
            artifact_id=artifact_id,
            file_name_with_extension=file_name,
            file_data=file_data,
        )

        try:
            artifact = await self.artifact_repo.create(
                id=artifact_id,
                model_id=model_id,
                file_name=file_name,
                object_key=key,
                size=len(file_data),
                is_active=True,
            )
        except Exception:
            await self.storage_repo.delete_artifact(key)
            raise

        return artifact

    async def download_artifact(self, artifact_id: uuid.UUID) -> bytes:
        artifact = await self.artifact_repo.get(artifact_id)
        return await self.storage_repo.download_artifact(artifact.object_key)
