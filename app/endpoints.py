import json
import uuid
from typing import List, Optional, Dict

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from app.dependencies import get_registry_service
from app.errors import ArtifactNotFoundError, ModelNotFoundError
from app.models.schemas import ArtifactResponse, ModelResponse, ModelUpdate
from app.services.model_registry import ModelRegistryService

router = APIRouter(prefix="", tags=["models"])


@router.get("/models", response_model=List[ModelResponse])
async def list_models(
    service: ModelRegistryService = Depends(get_registry_service),
):
    return await service.list_models()


@router.get("/models/{model_id}", response_model=ModelResponse)
async def get_model(
    model_id: uuid.UUID,
    service: ModelRegistryService = Depends(get_registry_service),
):
    try:
        return await service.get_model(model_id)
    except ModelNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/models/{model_id}/download")
async def download_model(
    model_id: uuid.UUID,
    service: ModelRegistryService = Depends(get_registry_service),
):
    try:
        file_data = await service.download_model(model_id)
        model = await service.get_model(model_id)
        extension = model.metadata["extension"]
        filename = f"{model.name}.{extension}"
    except ModelNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise
        raise HTTPException(status_code=400, detail=str(e))

    return Response(
        content=file_data,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.post("/models", response_model=ModelResponse, status_code=201)
async def create_model(
    name: str = Form(...),
    version: str = Form(...),
    team: str = Form(...),
    type: str = Form(...),
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    status: str = Form("development"),
    tag: Optional[str] = Form(None),
    metadata: Optional[str] = Form(None),
    is_active: bool = Form(True),
    service: ModelRegistryService = Depends(get_registry_service),
):
    meta_dict = {}
    if metadata:
        try:
            meta_dict = json.loads(metadata)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON in metadata")

    if not file.filename:
        raise HTTPException(status_code=400, detail="File must have a name")
    extension = file.filename.split(".")[-1]

    file_data = await file.read()

    try:
        model = await service.create_model(
            name=name,
            version=version,
            team=team,
            type=type,
            file_data=file_data,
            extension=extension,
            description=description,
            status=status,
            tag=tag,
            metadata=meta_dict,
            is_active=is_active,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return model


@router.put("/models/{model_id}", response_model=ModelResponse)
async def update_model(
    model_id: uuid.UUID,
    update_data: ModelUpdate,
    service: ModelRegistryService = Depends(get_registry_service),
):
    changes = update_data.model_dump(exclude_unset=True)
    if not changes:
        return await service.get_model(model_id)

    try:
        model = await service.update_model(model_id, **changes)
    except ModelNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return model


@router.delete("/models/{model_id}", response_model=ModelResponse)
async def delete_model(
    model_id: uuid.UUID,
    service: ModelRegistryService = Depends(get_registry_service),
):
    try:
        model = await service.delete_model(model_id)
    except ModelNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return model


@router.post(
    "/models/{model_id}/artifacts", response_model=ArtifactResponse, status_code=201
)
async def add_artifact(
    model_id: uuid.UUID,
    file: UploadFile = File(...),
    service: ModelRegistryService = Depends(get_registry_service),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="File must have a name")

    file_data = await file.read()

    try:
        artifact = await service.add_artifact(
            model_id=model_id,
            file_name=file.filename,
            file_data=file_data,
        )
    except ModelNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return artifact


@router.get("/models/{model_id}/artifacts/{artifact_id}")
async def download_artifact(
    model_id: uuid.UUID,
    artifact_id: uuid.UUID,
    service: ModelRegistryService = Depends(get_registry_service),
):
    try:
        artifact = await service.artifact_repo.get(artifact_id)
        if artifact.model_id != model_id:
            raise HTTPException(
                status_code=404, detail="Artifact not found for this model"
            )

        file_data = await service.download_artifact(artifact_id)
    except ArtifactNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return Response(
        content=file_data,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename={artifact.file_name}"},
    )
