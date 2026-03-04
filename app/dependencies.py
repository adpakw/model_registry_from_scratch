from app.services.model_registry import ModelRegistryService


async def get_registry_service() -> ModelRegistryService:
    return ModelRegistryService()
