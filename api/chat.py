from fastapi import APIRouter
from pydantic import BaseModel
from core.chain import chat_chain
router = APIRouter()
class ChatRequest(BaseModel):
    text:str
    session_id:str

@router.post("/chat")
async def chat(req: ChatRequest):
    result = chat_chain.invoke(
        {"input": req.text},
        config={"configurable":{"session_id":req.session_id}}
    )
    return {"reply":result.content}