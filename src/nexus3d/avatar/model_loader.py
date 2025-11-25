"""3D avatar model loading and management."""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from pygltflib import GLTF2

from nexus3d.core.exceptions import AvatarLoadError, InvalidModelFormatError, ModelNotFoundError
from nexus3d.core.logger import get_logger

logger = get_logger(__name__)


class AvatarMetadata(BaseModel):
    """
    Avatar metadata.

    Attributes:
        name: Avatar name.
        format: Model format (glb, gltf, vrm).
        node_count: Number of nodes in the model.
        has_animations: Whether model has animations.
    """

    name: str
    format: str
    node_count: int = 0
    has_animations: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class Avatar(BaseModel):
    """
    3D Avatar model.

    Attributes:
        path: Path to model file.
        model: Loaded GLTF model object.
        metadata: Avatar metadata.
    """

    model_config = {"arbitrary_types_allowed": True}

    path: Path
    model: Any  # GLTF2 object
    metadata: AvatarMetadata

    def get_node(self, name: str) -> Any | None:
        """
        Get a node by name.

        Args:
            name: Node name.

        Returns:
            Node object if found, None otherwise.
        """
        if not self.model or not hasattr(self.model, "nodes"):
            return None

        for node in self.model.nodes:
            if hasattr(node, "name") and node.name == name:
                return node
        return None

    def list_nodes(self) -> list[str]:
        """
        List all node names in the model.

        Returns:
            List of node names.
        """
        if not self.model or not hasattr(self.model, "nodes"):
            return []

        return [node.name for node in self.model.nodes if hasattr(node, "name") and node.name]

    def save(self, output_path: Path | None = None) -> None:
        """
        Save the model to a file.

        Args:
            output_path: Output file path (uses original path if not provided).

        Raises:
            AvatarLoadError: If save fails.
        """
        save_path = output_path or self.path
        try:
            logger.debug("Saving avatar model", path=str(save_path))
            self.model.save(str(save_path))
            logger.info("Avatar model saved", path=str(save_path))
        except Exception as e:
            logger.error("Failed to save avatar model", error=str(e))
            raise AvatarLoadError(f"Failed to save model: {e}") from e


class AvatarLoader:
    """
    Avatar model loader supporting multiple 3D formats.

    This loader handles glTF, GLB, and VRM formats with comprehensive
    error handling and validation.
    """

    SUPPORTED_FORMATS = {".glb", ".gltf", ".vrm"}

    @staticmethod
    def load(model_path: str | Path) -> Avatar:
        """
        Load a 3D avatar model.

        Args:
            model_path: Path to the model file.

        Returns:
            Loaded Avatar object.

        Raises:
            ModelNotFoundError: If model file doesn't exist.
            InvalidModelFormatError: If model format is not supported.
            AvatarLoadError: If model loading fails.

        Example:
            >>> loader = AvatarLoader()
            >>> avatar = loader.load("models/character.glb")
            >>> print(avatar.metadata.name)
            character
        """
        path = Path(model_path)

        # Check if file exists
        if not path.exists():
            logger.error("Model file not found", path=str(path))
            raise ModelNotFoundError(f"Model file not found: {path}")

        # Check format
        if path.suffix.lower() not in AvatarLoader.SUPPORTED_FORMATS:
            logger.error("Unsupported model format", format=path.suffix)
            raise InvalidModelFormatError(
                f"Unsupported format: {path.suffix}. "
                f"Supported formats: {AvatarLoader.SUPPORTED_FORMATS}"
            )

        try:
            logger.info("Loading avatar model", path=str(path), format=path.suffix)

            # Load GLTF model
            model = GLTF2().load(str(path))

            # Extract metadata
            metadata = AvatarMetadata(
                name=path.stem,
                format=path.suffix[1:],  # Remove dot
                node_count=len(model.nodes) if model.nodes else 0,
                has_animations=bool(model.animations) if hasattr(model, "animations") else False,
            )

            logger.info(
                "Avatar model loaded successfully",
                name=metadata.name,
                nodes=metadata.node_count,
                animations=metadata.has_animations,
            )

            return Avatar(path=path, model=model, metadata=metadata)

        except Exception as e:
            logger.error("Failed to load avatar model", error=str(e), path=str(path))
            raise AvatarLoadError(f"Failed to load model from {path}: {e}") from e

    @staticmethod
    def validate_model(model_path: str | Path) -> bool:
        """
        Validate if a model can be loaded.

        Args:
            model_path: Path to the model file.

        Returns:
            True if valid, False otherwise.
        """
        try:
            AvatarLoader.load(model_path)
            return True
        except Exception as e:
            logger.debug("Model validation failed", error=str(e))
            return False
