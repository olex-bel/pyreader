from dataclasses import dataclass
from enum import Enum, auto
from PySide6.QtCore import QThreadPool, Signal, QObject
from translation_worker import TranslationWorker

class TranslationStatus(Enum):
    IDLE = auto()       
    IN_PROGRESS = auto()

@dataclass
class TranslationRequest:
    content: str

class TranslationController(QObject):

    translated = Signal(str)
    failed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent=parent)
        self.threadpool = QThreadPool.globalInstance()
        self.status: TranslationStatus = TranslationStatus.IDLE
        self.request: TranslationRequest | None = None
        self.worker: TranslationWorker | None = None

    def translate(self, request: TranslationRequest):
        if self.status != TranslationStatus.IDLE:
            return

        self.status = TranslationStatus.IN_PROGRESS
        self.request = request
        self.worker = TranslationWorker(self.request.content)
        self.worker.signals.translation_completed.connect(self._handle_success)
        self.worker.signals.translation_failed.connect(self._handle_error)
        self.threadpool.start(self.worker)

    def _handle_success(self, translated_text: str):
        self.status = TranslationStatus.IDLE
        self.translated.emit(translated_text)

    def _handle_error(self):
        self.status = TranslationStatus.IDLE
        self.failed.emit()
