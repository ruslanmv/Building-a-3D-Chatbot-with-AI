"""Animation controller for 3D avatars."""

from enum import Enum
from typing import Any

import numpy as np
from pydantic import BaseModel, Field

from nexus3d.avatar.model_loader import Avatar
from nexus3d.core.exceptions import AnimationError
from nexus3d.core.logger import get_logger

logger = get_logger(__name__)


class AnimationType(str, Enum):
    """Available animation types."""

    NEUTRAL = "neutral"
    SMILE = "smile"
    FROWN = "frown"
    WAVE = "wave"
    NOD = "nod"
    SHAKE_HEAD = "shake_head"
    ANGRY = "angry_expression"
    SURPRISED = "surprised_expression"
    FEARFUL = "fearful_expression"


class AnimationState(BaseModel):
    """
    Current animation state.

    Attributes:
        current_animation: Current animation type.
        frame: Current animation frame.
        progress: Animation progress (0.0 to 1.0).
    """

    current_animation: AnimationType = AnimationType.NEUTRAL
    frame: int = 0
    progress: float = Field(default=0.0, ge=0.0, le=1.0)


class AnimationController:
    """
    Controls avatar animations based on emotions and interactions.

    This controller applies animations to the 3D avatar model by manipulating
    node transformations (rotation, translation, scale).

    Attributes:
        avatar: Avatar model to animate.
        fps: Animation frames per second.
        state: Current animation state.
    """

    def __init__(self, avatar: Avatar, fps: int = 30) -> None:
        """
        Initialize animation controller.

        Args:
            avatar: Avatar model to animate.
            fps: Animation frames per second.
        """
        self.avatar = avatar
        self.fps = fps
        self.state = AnimationState()
        logger.info("Animation controller initialized", fps=fps)

    def apply_animation(self, animation_type: AnimationType) -> None:
        """
        Apply an animation to the avatar.

        Args:
            animation_type: Type of animation to apply.

        Raises:
            AnimationError: If animation fails.

        Example:
            >>> controller = AnimationController(avatar)
            >>> controller.apply_animation(AnimationType.SMILE)
        """
        try:
            logger.debug("Applying animation", animation=animation_type.value)

            # Update state
            self.state.current_animation = animation_type
            self.state.frame = 0
            self.state.progress = 0.0

            # Apply animation based on type
            if animation_type == AnimationType.SMILE:
                self._apply_smile()
            elif animation_type == AnimationType.WAVE:
                self._apply_wave()
            elif animation_type == AnimationType.NOD:
                self._apply_nod()
            elif animation_type == AnimationType.FROWN:
                self._apply_frown()
            elif animation_type == AnimationType.ANGRY:
                self._apply_angry_expression()
            elif animation_type == AnimationType.SURPRISED:
                self._apply_surprised_expression()
            elif animation_type == AnimationType.NEUTRAL:
                self._reset_to_neutral()

            logger.info("Animation applied", animation=animation_type.value)

        except Exception as e:
            logger.error("Failed to apply animation", error=str(e), animation=animation_type.value)
            raise AnimationError(f"Animation failed: {e}") from e

    def _apply_smile(self) -> None:
        """Apply smile animation (mouth corners up)."""
        mouth_node = self.avatar.get_node("Mouth")
        if mouth_node:
            # Scale mouth slightly wider and upward
            if hasattr(mouth_node, "scale"):
                mouth_node.scale = [1.2, 1.1, 1.0]
            logger.debug("Smile animation applied to mouth node")

    def _apply_frown(self) -> None:
        """Apply frown animation (mouth corners down)."""
        mouth_node = self.avatar.get_node("Mouth")
        if mouth_node:
            # Scale mouth slightly wider and downward
            if hasattr(mouth_node, "scale"):
                mouth_node.scale = [1.1, 0.9, 1.0]
            logger.debug("Frown animation applied to mouth node")

    def _apply_wave(self) -> None:
        """Apply wave animation (arm movement)."""
        arm_nodes = ["RightArm", "Right_Arm", "arm_R"]

        for node_name in arm_nodes:
            arm_node = self.avatar.get_node(node_name)
            if arm_node:
                # Rotate arm upward for wave
                if hasattr(arm_node, "rotation"):
                    # Quaternion rotation (x, y, z, w)
                    arm_node.rotation = [0.0, 0.5, 0.0, 0.866]  # ~60 degree rotation
                logger.debug("Wave animation applied", node=node_name)
                break

    def _apply_nod(self) -> None:
        """Apply nod animation (head movement up/down)."""
        head_nodes = ["Head", "head", "Head_Node"]

        for node_name in head_nodes:
            head_node = self.avatar.get_node(node_name)
            if head_node:
                # Tilt head slightly forward
                if hasattr(head_node, "rotation"):
                    head_node.rotation = [0.259, 0.0, 0.0, 0.966]  # ~30 degree tilt
                logger.debug("Nod animation applied", node=node_name)
                break

    def _apply_angry_expression(self) -> None:
        """Apply angry expression (eyebrows down, mouth tense)."""
        eyebrow_node = self.avatar.get_node("Eyebrows")
        mouth_node = self.avatar.get_node("Mouth")

        if eyebrow_node and hasattr(eyebrow_node, "rotation"):
            eyebrow_node.rotation = [-0.259, 0.0, 0.0, 0.966]  # Eyebrows down

        if mouth_node and hasattr(mouth_node, "scale"):
            mouth_node.scale = [0.9, 0.8, 1.0]  # Tense mouth

        logger.debug("Angry expression applied")

    def _apply_surprised_expression(self) -> None:
        """Apply surprised expression (eyes wide, mouth open)."""
        eyes_node = self.avatar.get_node("Eyes")
        mouth_node = self.avatar.get_node("Mouth")

        if eyes_node and hasattr(eyes_node, "scale"):
            eyes_node.scale = [1.3, 1.3, 1.0]  # Wide eyes

        if mouth_node and hasattr(mouth_node, "scale"):
            mouth_node.scale = [1.2, 1.4, 1.0]  # Open mouth

        logger.debug("Surprised expression applied")

    def _reset_to_neutral(self) -> None:
        """Reset all nodes to neutral position."""
        # Reset common nodes to default transforms
        for node_name in ["Mouth", "Eyes", "Eyebrows", "Head", "RightArm", "LeftArm"]:
            node = self.avatar.get_node(node_name)
            if node:
                if hasattr(node, "scale"):
                    node.scale = [1.0, 1.0, 1.0]
                if hasattr(node, "rotation"):
                    node.rotation = [0.0, 0.0, 0.0, 1.0]  # Identity quaternion
                if hasattr(node, "translation"):
                    node.translation = [0.0, 0.0, 0.0]

        logger.debug("Reset to neutral state")

    def update(self, delta_time: float) -> None:
        """
        Update animation state.

        Args:
            delta_time: Time since last update in seconds.
        """
        self.state.frame += 1
        # Calculate progress based on frame and fps
        max_frames = self.fps * 2  # 2 second animations
        self.state.progress = min(1.0, self.state.frame / max_frames)

    def get_recommended_animation(self, emotion: str) -> AnimationType:
        """
        Get recommended animation for an emotion.

        Args:
            emotion: Emotion name.

        Returns:
            Recommended animation type.
        """
        emotion_map = {
            "happy": AnimationType.SMILE,
            "sad": AnimationType.FROWN,
            "angry": AnimationType.ANGRY,
            "surprised": AnimationType.SURPRISED,
            "fearful": AnimationType.FEARFUL,
            "neutral": AnimationType.NEUTRAL,
        }
        return emotion_map.get(emotion.lower(), AnimationType.NEUTRAL)
