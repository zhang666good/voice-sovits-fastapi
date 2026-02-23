from pydantic import BaseModel


class VoiceRequest(BaseModel):
    text:str
    session_id:str

