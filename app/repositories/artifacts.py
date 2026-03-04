import uuid
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from app.clients.postgres import get_pg_connection
from app.errors import ArtifactNotFoundError
from app.models.artifact import Artifact


@dataclass(frozen=True)
class ArtifactPostgresStorage:
    async def create(
        self,
        id: uuid.UUID,
        model_id: uuid.UUID,
        file_name: str,
        object_key: str,
        size: int,
        is_active: bool = True,
    ) -> Mapping[str, Any]:
        query = """
            INSERT INTO artifacts (id, model_id, file_name, object_key, size, is_active)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING *
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(
                query, id, model_id, file_name, object_key, size, is_active
            )
            return dict(row)

    async def delete(self, id: uuid.UUID) -> Mapping[str, Any]:
        query = """
            DELETE FROM artifacts
            WHERE id = $1::UUID
            RETURNING *
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(query, id)
            if row:
                return dict(row)
            raise ArtifactNotFoundError(f"Artifact with id {id} not found")

    async def select(self, id: uuid.UUID) -> Mapping[str, Any]:
        query = """
            SELECT *
            FROM artifacts
            WHERE id = $1::UUID
            LIMIT 1
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(query, id)
            if row:
                return dict(row)
            raise ArtifactNotFoundError(f"Artifact with id {id} not found")

    async def select_many(self) -> Sequence[Mapping[str, Any]]:
        query = """
            SELECT *
            FROM artifacts
        """
        async with get_pg_connection() as connection:
            rows = await connection.fetch(query)
            return [dict(row) for row in rows]

    async def select_by_model_id(
        self, model_id: uuid.UUID
    ) -> Sequence[Mapping[str, Any]]:
        query = """
            SELECT *
            FROM artifacts
            WHERE model_id = $1::UUID
        """
        async with get_pg_connection() as connection:
            rows = await connection.fetch(query, model_id)
            return [dict(row) for row in rows]

    async def update(self, id: uuid.UUID, **updates: Any) -> Mapping[str, Any]:
        forbidden_fields = {"id", "model_id", "created_at"}
        keys = []
        args = []
        for key, value in updates.items():
            if key in forbidden_fields:
                continue
            keys.append(key)
            args.append(value)

        if not keys:
            return await self.select(id)

        fields_str = ", ".join(f"{key} = ${i + 2}" for i, key in enumerate(keys))
        query = f"""
            UPDATE artifacts
            SET {fields_str}
            WHERE id = $1::UUID
            RETURNING *
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(query, id, *args)
            if row:
                return dict(row)
            raise ArtifactNotFoundError(f"Artifact with id {id} not found")


@dataclass(frozen=True)
class ArtifactRepository:
    artifact_postgres_storage: ArtifactPostgresStorage = ArtifactPostgresStorage()

    async def create(
        self,
        id: uuid.UUID,
        model_id: uuid.UUID,
        file_name: str,
        object_key: str,
        size: int,
        is_active: bool = True,
    ) -> Artifact:
        raw_artifact = await self.artifact_postgres_storage.create(
            id=id,
            model_id=model_id,
            file_name=file_name,
            object_key=object_key,
            size=size,
            is_active=is_active,
        )
        return Artifact(**raw_artifact)

    async def get(self, id: uuid.UUID) -> Artifact:
        raw_artifact = await self.artifact_postgres_storage.select(id)
        return Artifact(**raw_artifact)

    async def delete(self, id: uuid.UUID) -> Artifact:
        raw_artifact = await self.artifact_postgres_storage.delete(id)
        return Artifact(**raw_artifact)

    async def update(self, id: uuid.UUID, **changes: Any) -> Artifact:
        raw_artifact = await self.artifact_postgres_storage.update(id, **changes)
        return Artifact(**raw_artifact)

    async def get_many(self) -> Sequence[Artifact]:
        raw_artifacts = await self.artifact_postgres_storage.select_many()
        return [Artifact(**raw) for raw in raw_artifacts]

    async def get_many_by_model_id(self, model_id: uuid.UUID) -> Sequence[Artifact]:
        raw_artifacts = await self.artifact_postgres_storage.select_by_model_id(
            model_id
        )
        return [Artifact(**raw) for raw in raw_artifacts]
