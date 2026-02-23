import asyncio
from pathlib import Path
from time import sleep

from fastapi import APIRouter,HTTPException
from fastapi.responses import FileResponse
from starlette.responses import JSONResponse

from services.tts_service import TEMP_AUDIO_STORE
router = APIRouter()

@router.get("/audio/{audio_id}")
async def get_audio(audio_id: str, wait: bool = False, max_wait: int = 30):
    """
    获取音频文件

    Args:
        audio_id: 音频ID
        wait: 是否等待文件生成
        max_wait: 最大等待时间(秒)
    """
    file_path = TEMP_AUDIO_STORE.get(audio_id)

    # 如果文件不存在且允许等待
    if not file_path and wait:
        wait_time = 0
        while wait_time < max_wait:
            await asyncio.sleep(10)  # 等待1秒
            wait_time += 1
            file_path = TEMP_AUDIO_STORE.get(audio_id)
            if file_path:
                break

        # 如果等待后仍然没有文件
        if not file_path:
            return JSONResponse(
                status_code=404,
                content={
                    "error": "音频文件生成超时",
                    "audio_id": audio_id,
                    " waited_seconds": wait_time
                }
            )

    # 文件路径处理
    if not file_path:
        raise HTTPException(status_code=404, detail="音频文件未找到")

    file_path = Path(file_path)

    # 验证文件是否存在
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"音频文件不存在: {file_path}")

    print("audio接口:", audio_id, file_path)
    return FileResponse(file_path, media_type="audio/wav")


@router.get("/audio/status/{audio_id}")
async def get_audio_status(audio_id: str):
    """检查音频文件生成状态"""
    file_path = TEMP_AUDIO_STORE.get(audio_id)

    if not file_path:
        return {"status": "pending", "message": "音频生成中"}

    file_path = Path(file_path)
    if file_path.exists():
        return {
            "status": "ready",
            "message": "音频已准备就绪",
            "file_size": file_path.stat().st_size if file_path.exists() else 0
        }
    else:
        return {"status": "error", "message": "音频文件不存在"}