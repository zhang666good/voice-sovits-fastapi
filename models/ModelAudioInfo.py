import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict

from pydantic import BaseModel


class AudioInfo:
    """
    音频信息管理类
    """

    def __init__(self, local_file_path: str, base_url: str = "", ref_audio_path: str = ""):
        """
        从WAV文件路径创建AudioInfo实例

        Args:
            local_file_path: WAV文件路径（支持相对路径和绝对路径）
            base_url: 基础URL（可选）
            ref_audio_path: 参考音频路径（可选）
        """
        # 使用Path处理路径标准化
        try:
            file_path = Path(local_file_path).resolve()
        except Exception as e:
            raise ValueError(f"路径解析失败: {local_file_path}, 错误: {e}")

        # 验证文件存在性
        if not file_path.exists():
            raise FileNotFoundError(f"音频文件不存在: {file_path}")

        # 验证是否为文件（而非目录）
        if not file_path.is_file():
            raise ValueError(f"路径不是有效文件: {file_path}")

        # 设置标准化路径
        self.local_audio_path = str(file_path)
        self.orig_name = file_path.name
        self.size = file_path.stat().st_size
        self.base_url = base_url
        self.ref_audio_path = ref_audio_path or str(file_path)

    def get_audio_info(self) -> dict:
        """
        获取音频信息字典

        Returns:
            包含音频信息的字典
        """
        return {
            "path": self.ref_audio_path,
            "url": f"{self.base_url}/file={self.ref_audio_path}" if self.base_url else "",
            "orig_name": self.orig_name,
            "size": self.size,
            "mime_type": "audio/wav",
            "meta": {"_type": "gradio.FileData"}
        }

    def get_local_path(self) -> str:
        """获取本地文件路径"""
        return self.local_audio_path

    def validate_file(self) -> bool:
        """验证文件是否仍然存在且有效"""
        try:
            file_path = Path(self.local_audio_path)
            return file_path.exists() and file_path.is_file()
        except:
            return False

    @classmethod
    def from_relative_path(cls, relative_path: str, base_dir: Optional[str] = None, **kwargs):
        """
        从相对路径创建实例

        Args:
            relative_path: 相对于基目录的路径
            base_dir: 基目录（默认为当前文件所在目录的上级目录）
            **kwargs: 其他参数传递给构造函数
        """
        if base_dir is None:
            base_dir = Path(__file__).parent.parent

        absolute_path = Path(base_dir) / relative_path
        return cls(str(absolute_path), **kwargs)


@dataclass
class TTSModel:
    """
    TTS模型配置管理类（保持原始路径格式）
    """
    gpt_model: str = "GPT_weights_v2Pro/xxb-e30.ckpt"
    sovits_model: str = "SoVITS_weights_v2Pro/xxb_e20_s1900.pth"

    def __post_init__(self):
        """初始化后只验证路径，不进行标准化"""
        self._validate_model_paths()

    def _validate_model_paths(self):
        """验证模型路径格式"""
        if not self.gpt_model or not isinstance(self.gpt_model, str):
            raise ValueError("GPT模型路径不能为空且必须是字符串")

        if not self.sovits_model or not isinstance(self.sovits_model, str):
            raise ValueError("SoVITS模型路径不能为空且必须是字符串")

    def set_gpt_model(self, gpt_model: str) -> None:
        """设置GPT模型路径（保持原始格式）"""
        if not gpt_model:
            raise ValueError("GPT模型路径不能为空")
        self.gpt_model = gpt_model
        self._validate_model_paths()

    def set_sovits_model(self, sovits_model: str) -> None:
        """设置SoVITS模型路径（保持原始格式）"""
        if not sovits_model:
            raise ValueError("SoVITS模型路径不能为空")
        self.sovits_model = sovits_model
        self._validate_model_paths()

    def get_model_info(self) -> Dict[str, str]:
        """获取模型信息（保持原始路径）"""
        return {
            "gpt_model": self.gpt_model,  # 保持原始路径
            "sovits_model": self.sovits_model,  # 保持原始路径
            "gpt_filename": Path(self.gpt_model).name if self.gpt_model else "",
            "sovits_filename": Path(self.sovits_model).name if self.sovits_model else ""
        }

    def get_model_paths(self) -> Dict[str, Path]:
        """获取Path对象形式的模型路径（仅用于文件操作）"""
        return {
            "gpt_model": Path(self.gpt_model) if self.gpt_model else Path(),
            "sovits_model": Path(self.sovits_model) if self.sovits_model else Path()
        }

    def validate_model_files(self) -> Dict[str, bool]:
        """验证模型文件是否存在（临时使用）"""
        paths = self.get_model_paths()
        return {
            "gpt_model_exists": paths["gpt_model"].exists() if paths["gpt_model"] else False,
            "sovits_model_exists": paths["sovits_model"].exists() if paths["sovits_model"] else False
        }

    @classmethod
    def from_config_file(cls, config_path: str) -> 'TTSModel':
        """从配置文件创建实例"""
        import json
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return cls(
                    gpt_model=config.get('gpt_model', cls.gpt_model),
                    sovits_model=config.get('sovits_model', cls.sovits_model)
                )
        else:
            return cls()

    def to_config_file(self, config_path: str) -> None:
        """保存配置到文件"""
        import json
        config = {
            'gpt_model': self.gpt_model,
            'sovits_model': self.sovits_model
        }
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)


if __name__ == '__main__':
    a = AudioInfo(local_file_path="D:\\code\\python\\langchain_learn\\voice-sovits-fastapi\\services\\xxb_36.wav")
    b =TTSModel(gpt_model="dfdsed",sovits_model="efsf")
    print(b.get_model_info())





