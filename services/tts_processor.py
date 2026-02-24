# services/tts_processor.py
from typing import Dict, List, Optional
from core.config import base_url, session_hash
from services.text_split import split_text
from services.tts_service import generate_tts
from models.ModelAudioInfo import AudioInfo


class TTSProcessor:
    """TTS处理器 - 独立的语音转换服务"""

    def __init__(self, default_audio_path: str = None):
        self.default_audio_path = default_audio_path or "services/xxb_36.wav"
        self.base_url = base_url
        self.session_hash = session_hash

    def process_text_to_speech(self, text: str, language: str = "中文") -> Dict[str, str]:
        """
        将文本转换为语音

        Args:
            text: 待转换的文本
            language: 语言类型

        Returns:
            包含text和audio_id的字典
        """
        # 1. 文本切分
        split_result = split_text(self.session_hash, text, self.base_url)
        processed_text = " ".join([seg.replace("\n", " ") for seg in split_result])

        # 2. 准备音频信息
        audio_info = self._prepare_audio_info()

        # 3. 生成TTS音频
        audio_id = generate_tts(
            self.session_hash,
            processed_text,
            language,
            self.base_url,
            audio_info
        )

        return {
            "text": text,
            "audio_id": audio_id
        }

    def _prepare_audio_info(self) -> Dict:
        """准备音频信息字典"""
        # 这里可以从全局状态或其他配置获取
        ref_audio_path = self._get_reference_audio_path()

        return {
            "path": ref_audio_path,
            "url": f"{self.base_url}/file={ref_audio_path}",
            "orig_name": "xxb_36.wav",
            "size": 1217204,
            "mime_type": "audio/wav",
            "meta": {"_type": "gradio.FileData"}
        }

    def _get_reference_audio_path(self) -> str:
        """获取参考音频路径"""
        # 可以从多种来源获取：
        # 1. 全局状态
        # 2. 配置文件
        # 3. 参数传入
        from api.voice import GLOBAL_TTS_STATUS
        return GLOBAL_TTS_STATUS.get("default_ref_audio", self.default_audio_path)

    async def process_text_to_speech_async(self, text: str, language: str = "中文") -> Dict[str, str]:
        """异步版本的文本转语音"""
        # 可以在这里实现异步处理逻辑
        return self.process_text_to_speech(text, language)
