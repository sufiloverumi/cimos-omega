from __future__ import annotations
from dataclasses import dataclass
from uuid import uuid4
from .domain import QAResult, utc_now

@dataclass(frozen=True)
class MediaAsset:
    uri: str
    width: int
    height: int
    duration_seconds: float
    playable: bool
    has_audio: bool
    caption_count: int
    black_frame_ratio: float
    metadata_complete: bool
    policy_pass: bool
    duplicate_detected: bool
    content_id: str = "unknown"

class QAGate:
    def __init__(self, expected_width=1080, expected_height=1920, require_audio=True, require_captions=True, max_black_frame_ratio=0.20):
        self.expected_width = expected_width; self.expected_height = expected_height; self.require_audio = require_audio; self.require_captions = require_captions; self.max_black_frame_ratio = max_black_frame_ratio
    def evaluate(self, asset: MediaAsset) -> QAResult:
        checks = {'dimensions': asset.width == self.expected_width and asset.height == self.expected_height, 'playable': asset.playable and asset.duration_seconds > 0, 'audio': (not self.require_audio) or asset.has_audio, 'captions': (not self.require_captions) or asset.caption_count > 0, 'black_frame_ratio': asset.black_frame_ratio <= self.max_black_frame_ratio, 'metadata': asset.metadata_complete, 'policy': asset.policy_pass, 'duplicate': not asset.duplicate_detected}
        failed = tuple(k for k, v in checks.items() if not v)
        return QAResult(str(uuid4()), asset.content_id, not failed, checks, failed, utc_now(), (asset.uri,))
