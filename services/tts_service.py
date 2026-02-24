import asyncio
import shutil
import time
from pathlib import Path

import requests
import uuid
from services.utils import sse_listen, get_event_id

TEMP_AUDIO_STORE={}
SAFE_AUDIO_DIR = Path("./temp_audio")
SAFE_AUDIO_DIR.mkdir(exist_ok=True)
BASE_URL="http://192.168.50.193:9872"

async def cleanup_temp_audio(expire_seconds=3600):
    while True:
        now = time.time()
        remove_ids = []
        for audio_id, path in TEMP_AUDIO_STORE.items():
            if not path.exists() or now - path.stat().st_mtime > expire_seconds:
                try:
                    path.unlink()
                except:
                    pass
                remove_ids.append(audio_id)
        for audio_id in remove_ids:
            TEMP_AUDIO_STORE.pop(audio_id, None)
        await asyncio.sleep(300)  # 每5分钟检查一次


def generate_tts(session_hash: str, text: str, speaker: str, base_url: str, ref_audio_info: dict = None):
    """调用GPT-SoVITS合成语音返回音频文件URL"""
    try:
        # 构造参考音频信息（如果没有提供则使用默认值）
        if ref_audio_info is None:
            # 默认参考音频信息
            ref_audio_info = {
                "path": "E:\\software\\GPT-SoVITS-v2pro-20250604\\GPT-SoVITS-v2pro-20250604\\TEMP\\gradio\\b4541fddd486dfe76ca9d18027c45af70123e94344c4f51c37d0d8a9e0079072\\xxb_36.wav",
                "url": "http://192.168.50.193:9872/file=E:\\software\\GPT-SoVITS-v2pro-20250604\\GPT-SoVITS-v2pro-20250604\\TEMP\\gradio\\b4541fddd486dfe76ca9d18027c45af70123e94344c4f51c37d0d8a9e0079072\\xxb_36.wav",
                "orig_name": "xxb_36.wav",
                "size": 1217204,
                "mime_type": "audio/wav",
                "meta": {"_type": "gradio.FileData"}
            }

        payload = {
            "data": [
                text,  # 文本内容
                speaker,  # 说话人
                ref_audio_info,  # 参考音频信息（字典格式）
                None,  # 参考音频文本（可选）
                "哇，谁住在这里呀，好漂亮，这个房子和那边风格还不一样哦。",  # 示例文本
                speaker,  # 目标说话人
                5,  # top_k
                1,  # top_p
                1,  # temperature
                "凑四句一切",  # 切分方式
                20,  # 语速
                1,  # 音量
                False,  # 是否启用NSF
                True,  # 是否启用增强
                0.3,  # emotion
                -1,  # seed
                True,  # 是否启用分桶
                True,  # 是否启用流式
                1.35,  # 音高
                32,  # 音频质量
                False  # 是否启用降噪
            ],
            "event_data": None,
            "fn_index": 1,
            "trigger_id": 0,
            "session_hash": session_hash
        }

        print(f"发送TTS请求，文本: {text}")
        print(ref_audio_info)
        print(f"参考音频路径: {ref_audio_info.get('path', '未知')}")

        response = requests.post(f"{base_url}/queue/join?", json=payload, timeout=30)
        response.raise_for_status()

        print("generate_tts调用sse")
        result = sse_listen(session_hash, base_url)

        if not result:
            raise Exception("SSE监听未返回有效数据")

        audio_info = result[0]
        print("打印audio_info", audio_info)

        remote_url = audio_info["url"]
        # 在 generate_tts 函数中添加URL端口修正逻辑
        remote_url = audio_info["url"]
        print("原始remote_url: " + remote_url)

        # 更完善的URL端口修正逻辑
        import re

        # 情况1: URL中包含 :80 端口，替换为 :9872
        if ':80/' in remote_url:
            corrected_url = remote_url.replace(':80/', ':9872/')
            print(f"修正80端口: {remote_url} -> {corrected_url}")
            remote_url = corrected_url
        # 情况2: URL中没有端口号，添加 :9872 端口
        elif re.match(r'^http://server\.wlove\.top/', remote_url):
            corrected_url = remote_url.replace('http://server.wlove.top/', 'http://server.wlove.top:9872/')
            print(f"添加缺失端口: {remote_url} -> {corrected_url}")
            remote_url = corrected_url
        # 情况3: 其他可能的端口问题
        elif ':80' in remote_url:
            corrected_url = re.sub(r':80(?=/|$)', ':9872', remote_url)
            if corrected_url != remote_url:
                print(f"修正其他80端口: {remote_url} -> {corrected_url}")
                remote_url = corrected_url
        else:
            print("URL端口无需修正")

        # 添加备选方案：如果主URL下载失败，尝试使用本地base_url
        try:
            r = requests.get(remote_url, stream=True, timeout=30)
            r.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"⚠️ 主URL下载失败: {e}")
            print("🔄 尝试使用本地base_url下载...")

            # 从audio_info中提取文件路径，构建本地下载URL
            file_path = audio_info.get("path", "")
            if file_path:
                from core.config import base_url
                local_download_url = f"{base_url}/file={file_path}"
                print(f"使用本地URL下载: {local_download_url}")
                r = requests.get(local_download_url, stream=True, timeout=30)
                r.raise_for_status()
            else:
                raise Exception(f"无法构建本地下载URL，原错误: {e}")

        # 随机生成audio_id
        audio_id = str(uuid.uuid4())
        local_path = SAFE_AUDIO_DIR / f"{audio_id}.wav"
        print("local_path", local_path)

        # 下载音频文件
        r = requests.get(remote_url, stream=True, timeout=30)
        with open(local_path, "wb") as f:
            shutil.copyfileobj(r.raw, f)

        # 保存映射
        TEMP_AUDIO_STORE[audio_id] = local_path
        print("TEMP_AUDIO_STORE[audio_id]", TEMP_AUDIO_STORE[audio_id])

        return audio_id

    except Exception as e:
        print(f"❌ TTS生成异常: {e}")
        raise

