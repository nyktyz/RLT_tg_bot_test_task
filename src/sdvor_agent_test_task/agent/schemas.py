from pydantic import BaseModel



class PostAskAgent(BaseModel):
    query: str


class PostAskAgentResponse(BaseModel):
    answer: str


class GetSystemPromptResponse(BaseModel):
    prompt: str



