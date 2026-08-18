from typing import Protocol

class ResourceProvider(Protocol):
    def get_resource(self, src: str) -> bytes | None:
        pass