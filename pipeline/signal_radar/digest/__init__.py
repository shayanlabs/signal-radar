"""The optional daily email digest. Off unless SIGNAL_RADAR_DIGEST_ENABLED=true."""

from .build import Digest, build_digest
from .send import DigestError, send_digest

__all__ = ["Digest", "DigestError", "build_digest", "send_digest"]
