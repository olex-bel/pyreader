
from typing import Callable, Tuple
from langchain_core.output_parsers import StrOutputParser
from llm.factory import create_model

class LLMService:

    def __init__(self, system_prompt: str | None = None) -> None:
        self.model = create_model()
        self.chain = self.model | StrOutputParser()
        self.system_prompt = system_prompt
    
    def stream_response(
        self,
        user_prompt: str,
        on_token: Callable[[str], None]
    ) -> None:
        messages: list[Tuple[str, str]] = []
        
        if self.system_prompt is not None:  
            messages.append(("system", self.system_prompt))
        messages.append(("human", user_prompt))

        for chunk in self.chain.stream(messages):
            on_token(chunk)

    def response(
        self,
        user_prompt: str,
    ) -> str:
        messages: list[Tuple[str, str]] = []
        parser = StrOutputParser()
        
        if self.system_prompt is not None:  
            messages.append(("system", self.system_prompt))
        messages.append(("human", user_prompt))
        model_response = self.model.invoke(messages)
        return parser.invoke(model_response)