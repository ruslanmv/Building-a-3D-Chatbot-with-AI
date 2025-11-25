"""Avatar system for 3D model loading, animation, and lip-sync."""

from nexus3d.avatar.animator import AnimationController, AnimationType
from nexus3d.avatar.lip_sync import LipSyncController, Phoneme
from nexus3d.avatar.model_loader import Avatar, AvatarLoader

__all__ = [
    "Avatar",
    "AvatarLoader",
    "AnimationController",
    "AnimationType",
    "LipSyncController",
    "Phoneme",
]
