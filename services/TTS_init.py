from api.voice import SESSION_LOCK, INITIALIZED_SESSIONS, GLOBAL_TTS_STATUS
from core.config import base_url
from services.ResponseManage import ResponseManage


class TTS_init:
    """
    TTS初始化类
    """
    tts_init_flag = False
    session_id: str
    ref_audio_path: str = None

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.tts_init_flag = False
        self.ref_audio_path = ""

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
            response_init = ResponseManage(base_url, self.session_id)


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

def get_ref_audio_info(ref_audio_path: str, base_url: str):
    if ref_audio_path:
        return {
            "path": ref_audio_path,
            "url": f"{base_url}/file={ref_audio_path}",
            "orig_name": "xxb_36.wav",
            "size": 1217204,
            "mime_type": "audio/wav",
            "meta": {"_type": "gradio.FileData"}
        }
    return  None
