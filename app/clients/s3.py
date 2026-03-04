from aiobotocore.session import get_session
from botocore.exceptions import ClientError

from app.config import settings


class MinioClient:
    def __init__(self):
        self.session = get_session()
        self.endpoint = settings.minio_endpoint
        self.access_key = settings.minio_access_key
        self.secret_key = settings.minio_secret_key
        self.secure = settings.minio_secure.lower()
        self.bucket = settings.minio_bucket

    async def _get_client(self):
        return self.session.create_client(
            "s3",
            endpoint_url=f'http{"s" if self.secure else ""}://{self.endpoint}',
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            use_ssl=self.secure,
        )

    async def create_bucket_if_not_exists(self):
        try:
            async with await self._get_client() as client:
                await client.head_bucket(Bucket=self.bucket)
        except ClientError as error:
            async with await self._get_client() as client:
                await client.create_bucket(Bucket=self.bucket)

    async def upload_file(self, key: str, data: bytes) -> None:
        async with await self._get_client() as client:
            await client.put_object(Bucket=self.bucket, Key=key, Body=data)

    async def download_file(self, key: str) -> bytes:
        async with await self._get_client() as client:
            response = await client.get_object(Bucket=self.bucket, Key=key)
            async with response["Body"] as stream:
                return await stream.read()

    async def delete_file(self, key: str) -> None:
        async with await self._get_client() as client:
            await client.delete_object(Bucket=self.bucket, Key=key)


minio_client = MinioClient()
