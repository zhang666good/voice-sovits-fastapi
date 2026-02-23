import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api.chat import router as chat_router
from api.voice import router as voice_router
from api.audio import router as audio_router
from services.tts_service import cleanup_temp_audio
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动后台任务
    cleanup_task = asyncio.create_task(cleanup_temp_audio())
    try:
        yield
    finally:
        # 关闭后台任务
        cleanup_task.cancel()
        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass

app = FastAPI()
# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 或 ["*"] 允许所有域
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(chat_router)
app.include_router(voice_router)
app.include_router(audio_router)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

