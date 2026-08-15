from typing import Protocol

class ResourceProvider(Protocol):
    def get_image_bytes(self, src: str) -> bytes | None:
        pass