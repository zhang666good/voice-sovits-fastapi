import time
import uuid
from threading import Lock
from time import sleep

from core.config import base_url
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from core.config import  event_id
import requests
import io
from core.chain import chat_chain
from core.config import session_hash
from services.ResponseManage import ResponseManage
from services.tts_service import generate_tts
from services.text_split import split_text
from services.ResponseManage import ResponseManage
from models.ModelAudioInfo import TTSModel,AudioInfo

from services.tts_processor import TTSProcessor

# 全局TTS处理器实例
tts_processor = TTSProcessor()


# 简单的全局状态管理
INITIALIZED_SESSIONS = set()  # 已初始化的session集合
SESSION_LOCK = Lock()  # 线程锁
GLOBAL_TTS_STATUS = {
    "is_initialized": False,           # TTS服务是否已初始化
    "last_init_time": None,            # 上次初始化时间
    "active_sessions": 0,              # 当前活跃会话数
    "total_requests": 0,               # 总请求数
    "failed_requests": 0,              # 失败请求数
    "default_ref_audio": ""            # 默认参考音频路径
}
router = APIRouter()

flag = False
class VoiceRequest(BaseModel):
    text:str
    session_id:str



class TTS_init:
    """
    TTS初始化类
    """
    tts_init_flag = False
    session_id: str
    ref_audio_path: str = None
    TTSModel: TTSModel
    AudioInfo: AudioInfo


    def __init__(self, session_id: str,TTSModel:TTSModel,AudioInfo:AudioInfo):
        self.session_id = session_id
        self.tts_init_flag = False
        self.ref_audio_path = ""
        self.TTSModel = TTSModel
        self.AudioInfo = AudioInfo

    # 修改 TTS_init 的 init 方法验证逻辑
    def init(self):
        """
        TTS初始化
        """

        with SESSION_LOCK:
            if self.session_id in INITIALIZED_SESSIONS:
                print(f"session_id: {self.session_id} 已初始化")
                self.tts_init_flag = True
                return True

        try:
            print(f"开始TTS初始化，session_id: {self.session_id}")

            # 请求初始化
            response_init = ResponseManage(base_url, self.session_id,self.TTSModel,self.AudioInfo)


            # 模型初始化
            print("正在进行模型初始化...")
            response_init.model_step()

            # 参考音频初始化
            print("正在进行参考音频初始化...")
            response_init.ck_wav_step()
            self.ref_audio_path = response_init.ref_audio_path

            if self.ref_audio_path and not GLOBAL_TTS_STATUS["default_ref_audio"]:
                GLOBAL_TTS_STATUS["default_ref_audio"] = self.ref_audio_path


            # 更宽松的验证条件 - 只要没有异常就算成功
            if response_init.tts_webui:
                with SESSION_LOCK:
                    INITIALIZED_SESSIONS.add(self.session_id)
                    self.tts_init_flag = True
                    # 更新活跃会话数
                    GLOBAL_TTS_STATUS["active_sessions"] += 1
                    # 标记为已初始化
                    GLOBAL_TTS_STATUS["is_initialized"] = True

                    print("✅ TTS初始化完成")
                    return True
            else:
                # 更新失败计数
                GLOBAL_TTS_STATUS["failed_requests"] += 1
                print("❌ TTS WebUI 访问异常")
                return False

        except Exception as e:
            print(f"❌ TTS初始化异常: {e}")
            # 异常时也更新失败计数
            GLOBAL_TTS_STATUS["failed_requests"] += 1
            return False

def get_ref_audio_info(self,ref_audio_path: str, base_url: str):
    self.AudioInfo.ref_audio_path=ref_audio_path
    print("get_ref_audio_info返回的信息")
    print(self.AudioInfo.get_audio_info())
    return self.AudioInfo.get_audio_info()

@router.post("/voice_chat_safe")
async def voice_chat(req: VoiceRequest):
    # 方法3：使用正斜杠（跨平台友好）
    audioinfo = AudioInfo(local_file_path="D:/code/python/langchain_learn/voice-sovits-fastapi/services/xxb_36.wav",base_url=base_url)

    ttsmodel = TTSModel(gpt_model="GPT_weights_v2Pro/xxb-e30.ckpt",sovits_model="SoVITS_weights_v2Pro/xxb_e20_s1900.pth")
    TTS_go = TTS_init(req.session_id, ttsmodel, audioinfo)
    if not TTS_go.init():
        return {"text": "TTS初始化失败", "audio_id": "语音不可用"}



    #AI生成回答
    result = chat_chain.invoke(
        {"input": req.text},
        config={"configurable":{"session_id":req.session_id}}
    )
    ai_text = result.content


    #切分文本
    split_result = split_text(session_hash,ai_text,base_url)
    processed_text = " ".join([seg.replace("\n", " ") for seg in split_result])
    print(split_result)
    #生成TTS音频
    # 生成TTS音频 - 使用全局变量中的默认参考音频路径
    ref_audio_path = GLOBAL_TTS_STATUS["default_ref_audio"]
    ref_audio_info = {
        "path": f"{ref_audio_path}",
        "url": f"{base_url}/file={ref_audio_path}",
        "orig_name": "xxb_36.wav",
        "size": 1217204,
        "mime_type": "audio/wav",
        "meta": {"_type": "gradio.FileData"}
    }

    audio_id = generate_tts(session_hash,processed_text, "中文",base_url, ref_audio_info)


    print(audio_id)
    return {"text": ai_text, "audio_id": audio_id}

