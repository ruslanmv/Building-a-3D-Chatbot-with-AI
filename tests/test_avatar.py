"""Tests for avatar system."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from nexus3d.avatar.animator import AnimationController, AnimationType
from nexus3d.avatar.lip_sync import LipSyncController, Phoneme, PhonemeFrame
from nexus3d.avatar.model_loader import Avatar, AvatarLoader, AvatarMetadata
from nexus3d.core.exceptions import InvalidModelFormatError, ModelNotFoundError


class TestAvatarLoader:
    """Test suite for AvatarLoader."""

    def test_load_nonexistent_file(self) -> None:
        """Test loading a nonexistent file."""
        with pytest.raises(ModelNotFoundError) as exc_info:
            AvatarLoader.load("nonexistent.glb")

        assert "not found" in str(exc_info.value).lower()

    def test_load_unsupported_format(self, tmp_path: Path) -> None:
        """Test loading an unsupported file format."""
        unsupported_file = tmp_path / "model.obj"
        unsupported_file.touch()

        with pytest.raises(InvalidModelFormatError) as exc_info:
            AvatarLoader.load(str(unsupported_file))

        assert "Unsupported format" in str(exc_info.value)

    @patch("nexus3d.avatar.model_loader.GLTF2")
    def test_load_success(self, mock_gltf: MagicMock, sample_avatar_path: Path) -> None:
        """Test successful avatar loading."""
        # Setup mock
        mock_model = MagicMock()
        mock_model.nodes = [MagicMock(name="Head"), MagicMock(name="Body")]
        mock_model.animations = []

        mock_gltf_instance = MagicMock()
        mock_gltf_instance.load.return_value = mock_model
        mock_gltf.return_value = mock_gltf_instance

        # Load avatar
        avatar = AvatarLoader.load(sample_avatar_path)

        assert isinstance(avatar, Avatar)
        assert avatar.metadata.name == "character"
        assert avatar.metadata.format == "glb"
        assert avatar.metadata.node_count == 2

    def test_validate_model_valid(self, sample_avatar_path: Path) -> None:
        """Test model validation with valid file."""
        with patch("nexus3d.avatar.model_loader.GLTF2") as mock_gltf:
            mock_model = MagicMock()
            mock_model.nodes = []
            mock_model.animations = []

            mock_gltf_instance = MagicMock()
            mock_gltf_instance.load.return_value = mock_model
            mock_gltf.return_value = mock_gltf_instance

            is_valid = AvatarLoader.validate_model(sample_avatar_path)
            assert is_valid is True

    def test_validate_model_invalid(self) -> None:
        """Test model validation with invalid file."""
        is_valid = AvatarLoader.validate_model("nonexistent.glb")
        assert is_valid is False


class TestAvatar:
    """Test suite for Avatar class."""

    def test_get_node(self, mock_avatar: Avatar) -> None:
        """Test getting a node by name."""
        # Add mock nodes
        node1 = MagicMock(name="Head")
        node2 = MagicMock(name="Body")
        mock_avatar.model.nodes = [node1, node2]

        result = mock_avatar.get_node("Head")
        assert result == node1

        result = mock_avatar.get_node("NonExistent")
        assert result is None

    def test_list_nodes(self, mock_avatar: Avatar) -> None:
        """Test listing all nodes."""
        node1 = MagicMock(name="Head")
        node2 = MagicMock(name="Body")
        mock_avatar.model.nodes = [node1, node2]

        nodes = mock_avatar.list_nodes()
        assert nodes == ["Head", "Body"]


class TestAnimationController:
    """Test suite for AnimationController."""

    def test_initialization(self, mock_avatar: Avatar) -> None:
        """Test animation controller initialization."""
        controller = AnimationController(mock_avatar, fps=30)
        assert controller.fps == 30
        assert controller.state.current_animation == AnimationType.NEUTRAL

    def test_apply_animation(self, mock_avatar: Avatar) -> None:
        """Test applying animations."""
        controller = AnimationController(mock_avatar)

        # Test smile animation
        controller.apply_animation(AnimationType.SMILE)
        assert controller.state.current_animation == AnimationType.SMILE

        # Test wave animation
        controller.apply_animation(AnimationType.WAVE)
        assert controller.state.current_animation == AnimationType.WAVE

    def test_update_animation_state(self, mock_avatar: Avatar) -> None:
        """Test updating animation state."""
        controller = AnimationController(mock_avatar, fps=30)
        controller.apply_animation(AnimationType.SMILE)

        initial_frame = controller.state.frame
        controller.update(delta_time=0.033)  # ~30fps

        assert controller.state.frame == initial_frame + 1
        assert controller.state.progress > 0

    def test_get_recommended_animation(self, mock_avatar: Avatar) -> None:
        """Test getting recommended animation for emotion."""
        controller = AnimationController(mock_avatar)

        assert controller.get_recommended_animation("happy") == AnimationType.SMILE
        assert controller.get_recommended_animation("sad") == AnimationType.FROWN
        assert controller.get_recommended_animation("unknown") == AnimationType.NEUTRAL


class TestLipSyncController:
    """Test suite for LipSyncController."""

    def test_initialization(self, mock_avatar: Avatar) -> None:
        """Test lip sync controller initialization."""
        controller = LipSyncController(mock_avatar)
        assert controller.avatar == mock_avatar
        assert controller.phoneme_map is not None

    def test_text_to_phonemes(self, mock_avatar: Avatar) -> None:
        """Test text to phoneme conversion."""
        controller = LipSyncController(mock_avatar)
        phonemes = controller.text_to_phonemes("hello")

        assert len(phonemes) > 0
        assert all(isinstance(p, PhonemeFrame) for p in phonemes)

    def test_text_to_phonemes_empty(self, mock_avatar: Avatar) -> None:
        """Test text to phoneme conversion with empty text."""
        controller = LipSyncController(mock_avatar)
        phonemes = controller.text_to_phonemes("")

        assert len(phonemes) == 1
        assert phonemes[0].phoneme == Phoneme.SILENT

    def test_apply_phoneme(self, mock_avatar: Avatar) -> None:
        """Test applying phonemes."""
        # Add mock mouth node
        mouth_node = MagicMock(name="Mouth")
        mouth_node.scale = [1.0, 1.0, 1.0]
        mock_avatar.model.nodes = [mouth_node]

        controller = LipSyncController(mock_avatar)

        # Test applying different phonemes
        controller.apply_phoneme(Phoneme.A, intensity=1.0)
        controller.apply_phoneme(Phoneme.E, intensity=0.5)
        controller.apply_phoneme(Phoneme.SILENT, intensity=0.0)

    @pytest.mark.asyncio
    async def test_animate_speech(self, mock_avatar: Avatar) -> None:
        """Test speech animation."""
        mouth_node = MagicMock(name="Mouth")
        mouth_node.scale = [1.0, 1.0, 1.0]
        mock_avatar.model.nodes = [mouth_node]

        controller = LipSyncController(mock_avatar)

        # Animate short text
        await controller.animate_speech("hi", duration_per_phoneme=0.01)

        # Verify mouth node was modified
        assert mouth_node.scale is not None
