from PySide6.QtCore import QObject, Signal, QRunnable
from llm.service import LLMService
from llm.promts import TRANSLATE_SYSTEM_PROMPT

class TranslationWorkerSignals(QObject):
    translation_completed = Signal(tuple)
    translation_failed = Signal()


class TranslationWorker(QRunnable):
    
    def __init__(self, text_to_translate: str):
        super().__init__()
        self.text_to_translate = text_to_translate
        self.signals = TranslationWorkerSignals()
        self.llm_service = LLMService(system_prompt=TRANSLATE_SYSTEM_PROMPT)
    
    def run(self):
        text = TRANSLATE_SYSTEM_PROMPT.format(
            SOURCE_LANG='English',
            SOURCE_CODE='en',
            TARGET_LANG='Ukrainian',
            TARGET_CODE='uk',
            TEXT=self.text_to_translate
        )

        try:
            translated = self.llm_service.response(text)
            self.signals.translation_completed.emit(translated)
        except:
            self.signals.translation_failed.emit()
        
