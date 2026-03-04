import uuid

from app.clients.s3 import minio_client


class S3Repository:
    def __init__(self):
        self.client = minio_client

    def _get_model_key(self, model_id: uuid.UUID, file_name_with_extension: str) -> str:
        return f"models/{model_id}/{file_name_with_extension}"

    def _get_artifact_key(
        self, model_id: uuid.UUID, artifact_id: uuid.UUID, file_name_with_extension: str
    ) -> str:
        return f"models/{model_id}/artifacts/{artifact_id}/{file_name_with_extension}"

    async def upload_model(
        self, model_id: uuid.UUID, file_data: bytes, file_name_with_extension: str
    ) -> str:
        key = self._get_model_key(model_id, file_name_with_extension)
        await self.client.upload_file(key, file_data)
        return key

    async def download_model(self, model_id: uuid.UUID, file_name_with_extension: str) -> bytes:
        key = self._get_model_key(model_id, file_name_with_extension)
        return await self.client.download_file(key)

    async def delete_model(self, model_id: uuid.UUID, file_name_with_extension: str) -> None:
        key = self._get_model_key(model_id, file_name_with_extension)
        await self.client.delete_file(key)

    async def upload_artifact(
        self,
        model_id: uuid.UUID,
        artifact_id: uuid.UUID,
        file_name_with_extension: str,
        file_data: bytes,
    ) -> str:
        key = self._get_artifact_key(model_id, artifact_id, file_name_with_extension)
        await self.client.upload_file(key, file_data)
        return key

    async def download_artifact(self, key: str) -> bytes:
        return await self.client.download_file(key)

    async def delete_artifact(self, key: str) -> None:
        await self.client.delete_file(key)


s3_repository = S3Repository()
