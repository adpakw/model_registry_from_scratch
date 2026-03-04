from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.clients.s3 import minio_client
from app.endpoints import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await minio_client.create_bucket_if_not_exists()
    yield


app = FastAPI(
    title="Model Registry API",
    description="API for managing ML models and artifacts",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
