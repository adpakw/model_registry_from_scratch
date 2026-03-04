import json
import uuid
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional, Sequence

from app.clients.postgres import get_pg_connection
from app.errors import ModelNotFoundError
from app.models.model import Model


@dataclass(frozen=True)
class ModelPostgresStorage:
    async def create(
        self,
        id: uuid.UUID,
        name: str,
        version: str,
        team: str,
        type: str,
        extension: str,
        description: Optional[str] = None,
        status: str = "development",
        tag: Optional[str] = None,
        metadata: Optional[str] = None,
        is_active: bool = True,
    ) -> Mapping[str, Any]:
        query = """
            INSERT INTO models (id, name, version, team, description, status, tag, type, extension, metadata, is_active)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
            RETURNING *
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(
                query,
                id,
                name,
                version,
                team,
                description,
                status,
                tag,
                type,
                extension,
                metadata,
                is_active,
            )
            return dict(row)

    async def delete(self, id: uuid.UUID) -> Mapping[str, Any]:
        query = """
            DELETE FROM models
            WHERE id = $1::UUID
            RETURNING *
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(query, id)
            if row:
                return dict(row)
            raise ModelNotFoundError(f"Model with id {id} not found")

    async def select(self, id: uuid.UUID) -> Mapping[str, Any]:
        query = """
            SELECT *
            FROM models
            WHERE id = $1::UUID
            LIMIT 1
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(query, id)
            if row:
                return dict(row)
            raise ModelNotFoundError(f"Model with id {id} not found")

    async def select_many(self) -> Sequence[Mapping[str, Any]]:
        query = """
            SELECT *
            FROM models
        """
        async with get_pg_connection() as connection:
            rows = await connection.fetch(query)
            return [dict(row) for row in rows]

    async def update(self, id: uuid.UUID, **updates: Any) -> Mapping[str, Any]:
        keys = []
        args = []
        for key, value in updates.items():
            if key == "id":
                continue
            keys.append(key)
            args.append(value)

        if not keys:
            return await self.select(id)

        fields_str = ", ".join(f"{key} = ${i + 2}" for i, key in enumerate(keys))
        query = f"""
            UPDATE models
            SET {fields_str}
            WHERE id = $1::UUID
            RETURNING *
        """
        async with get_pg_connection() as connection:
            row = await connection.fetchrow(query, id, *args)
            if row:
                return dict(row)
            raise ModelNotFoundError(f"Model with id {id} not found")


@dataclass(frozen=True)
class ModelRepository:
    model_postgres_storage: ModelPostgresStorage = ModelPostgresStorage()

    async def create(
        self,
        id: uuid.UUID,
        name: str,
        version: str,
        team: str,
        type: str,
        extension: str,
        description: Optional[str] = None,
        status: str = "development",
        tag: Optional[str] = None,
        metadata: Optional[str] = None,
        is_active: bool = True,
    ) -> Model:
        raw_model = await self.model_postgres_storage.create(
            id=id,
            name=name,
            version=version,
            team=team,
            type=type,
            extension=extension,
            description=description,
            status=status,
            tag=tag,
            metadata=metadata,
            is_active=is_active,
        )
        return Model(**raw_model)

    async def get(self, id: uuid.UUID) -> Model:
        raw_model = await self.model_postgres_storage.select(id)
        return Model(**raw_model)

    async def delete(self, id: uuid.UUID) -> Model:
        raw_model = await self.model_postgres_storage.delete(id)
        return Model(**raw_model)

    async def update(self, id: uuid.UUID, **changes: Any) -> Model:
        raw_model = await self.model_postgres_storage.update(id, **changes)
        return Model(**raw_model)

    async def get_many(self) -> Sequence[Model]:
        raw_models = await self.model_postgres_storage.select_many()
        return [Model(**raw) for raw in raw_models]
