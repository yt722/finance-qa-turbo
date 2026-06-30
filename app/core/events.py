from loguru import logger

from app.services.vector_store import VectorStoreService
from app.services.model_manager import ModelManager
from app.agent.tool_registry import ToolRegistry


async def startup_event():
    logger.info("Initializing services...")
    # Initialize vector store
    VectorStoreService.get_instance()
    # Initialize model manager
    ModelManager.get_instance()
    # Register tools
    ToolRegistry.register_default_tools()
    logger.info("All services initialized.")


async def shutdown_event():
    logger.info("Cleaning up resources...")
    # Cleanup logic here
    logger.info("Cleanup completed.")
