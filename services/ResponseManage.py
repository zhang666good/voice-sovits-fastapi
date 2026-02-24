import os
import uuid
from time import sleep
from tkinter import BooleanVar
from models.ModelAudioInfo import TTSModel,AudioInfo

import requests



class ResponseManage:
    base_url: str=""
    session_hash: str=""
    event_id: str=""
    tts_webui=False
    upload_id: str=str(uuid.uuid4())[:8]
    init_url ="http://192.168.50.193:9874/"
    model_step_flag= False
    ck_wav_step_flag= False
    ref_audio_path:str=None
    local_file:str=None
    gpt_model:str="GPT_weights_v2Pro/xxb-e30.ckpt"
    sovits_model:str="SoVITS_weights_v2Pro/xxb_e20_s1900.pth"


    def __init__(self, base_url: str, session_hash: str = str(uuid.uuid4())[:8],TTSModel:TTSModel=None,AudioInfo:AudioInfo= None):

        print("初始化ResponseManage")
        self.base_url = base_url
        self.session_hash = session_hash
        self.gpt_model=TTSModel.get_model_info()["gpt_model"]
        self.sovits_model=TTSModel.get_model_info()["sovits_model"]
        self.local_file=AudioInfo.get_local_path()


        try:
            # 添加超时和异常处理
            tts_webui_code = requests.get(url=self.base_url, timeout=10).status_code
            print(f"TTS WebUI 状态码: {tts_webui_code}")
            if tts_webui_code == 200:
                self.tts_webui = True
            else:
                print("TTS WebUI 返回非200状态，尝试启动服务...")
                self.jump_to_tl()
        except requests.exceptions.ConnectionError:
            print("❌ 无法连接到 TTS WebUI 服务")
            print("💡 请检查:")
            print("   1. TTS服务是否已启动")
            print("   2. IP地址和端口是否正确")
            print("   3. 防火墙设置")
            self.tts_webui = False
        except requests.exceptions.Timeout:
            print("⏰ 连接 TTS WebUI 超时")
            self.tts_webui = False
        except Exception as e:
            print(f"初始化时发生未知错误: {e}")
            self.tts_webui = False

    #打开TTS推理WebUI
    def jump_to_tl(self):
        url = f"{self.init_url}/queue/join?"
        payload = {
            "data": [
                "GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large",
                "GPT_SoVITS/pretrained_models/chinese-hubert-base",
                "0",
                "GPT_weights_v2Pro/xxb-e30.ckpt",
                "SoVITS_weights_v2Pro/xxb_e20_s1900.pth",
                1

            ],
            "event_data": None,
            "fn_index": 25,
            "trigger_id": 219,
            "session_hash": self.session_hash
        }
        response = requests.post(url, json=payload)
        result = self.get_info_data()
        if "TTS推理WebUI已开启" in result:
            self.tts_webui = True

            return True
        else:
            print("TTS推理WebUI未开启")
            return False


    #获取event_id
    def get_event_id(self,resp: requests.Response):
        return resp.json()["event_id"]
    #选择gpt模型
    def select_gpt_model(self):

        url = f"{self.base_url}/queue/join?"
        payload = {
            "data": [f"{self.gpt_model}"],
            "event_data": None,
            "fn_index": 4,
            "trigger_id": 5,
            "session_hash": self.session_hash
        }

        response = requests.post(url, json=payload)
        print(response.json())
        sleep(50)
        if response.status_code == 200:
            print("选择gpt模型成功")
            print("\n")
            return self.get_event_id(response)
        else:
            print("选择GPT模型失败")
            return "选择GPT模型异常"


    def get_ref_audio_path(self):
        return self.get_ref_audio_path




    #选择SoVITS模型
    def select_sovits_model(self):
        url = f"{self.base_url}/queue/join?"
        payload = {
            "data": [f"{self.sovits_model}", "中文", "中文"],
            "event_data": None,
            "fn_index": 3,
            "trigger_id": 6,
            "session_hash": self.session_hash
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                return "选择SoVITS模型成功"

        except:
            return "选择SoVITS模型异常"

    #获取信息数据
    def get_info_data(self ):
        url = f"{self.base_url}/queue/data?session_hash={self.session_hash}"
        response = requests.get(url)
        return response.json()["data"]


    #上传参考音频文件第一步
    def upload_wav_ck_1(self,):
        url = f"{self.base_url}/upload_progress?upload_id={self.upload_id}"

        response = requests.get(url, headers={"Content-Type": "application/json", "Accept": "text/event-stream"})
        if response.status_code == 200:
            print("上传文件第一步请求成功")
            return True
        else:
            return False
    ##上传参考音频文件第二步
    def upload_wav_ck_2(self):
        """上传参考音频文件第二步 - 修复版本"""
        try:
            url = f"{self.base_url}/upload?upload_id={self.upload_id}"
            file_path = self.local_file

            # 验证文件是否存在
            if not os.path.exists(file_path):
                print(f"❌ 参考音频文件不存在: {file_path}")
                return False

            print(f"正在上传参考音频: {file_path}")

            with open(file_path, "rb") as f:
                files = {
                    "files": (os.path.basename(file_path), f, "audio/wav")
                }
                response = requests.post(url, files=files, timeout=30)

                print(f"上传响应状态码: {response.status_code}")

                if response.status_code == 200:
                    result = response.json()
                    if isinstance(result, list) and len(result) > 0:
                        audio_path = result[0]
                        print(f"✅ 参考音频上传成功: {audio_path}")
                        # 保存音频路径供后续使用
                        self.ref_audio_path = audio_path
                        return audio_path
                    else:
                        print(f"❌ 上传响应格式错误: {result}")
                        return False
                else:
                    print(f"❌ 上传失败，状态码: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return False

        except Exception as e:
            print(f"❌ 参考音频上传异常: {e}")
            return False

    #模型初始化
    # 修改 model_step 方法
    def model_step(self):
        if self.model_step_flag:
            print("模型初始化已执行")
        else:
            try:
                gpt_result = self.select_gpt_model()
                sovits_result = self.select_sovits_model()
                sleep(1)

                # 验证模型选择是否真正成功
                if (isinstance(gpt_result, str) and "异常" not in gpt_result and
                        isinstance(sovits_result, str) and "异常" not in sovits_result):
                    self.model_step_flag = True
                    print("✅ 模型初始化完成")
                else:
                    print("❌ 模型初始化失败")
                    print(f"GPT结果: {gpt_result}")
                    print(f"SoVITS结果: {sovits_result}")
            except Exception as e:
                print(f"❌ 模型初始化异常: {e}")



    # 修改 ck_wav_step 方法
    def ck_wav_step(self):
        """参考音频上传步骤 - 增强版"""
        if self.ck_wav_step_flag:
            print("参考音频上传已执行")
            return True
        else:
            try:
                print("开始参考音频上传...")

                # 执行两个上传步骤
                step1_success = self.upload_wav_ck_1()
                audio_path = self.upload_wav_ck_2()

                # 验证两个步骤都成功
                if step1_success and audio_path:
                    self.ck_wav_step_flag = True
                    self.ref_audio_path = audio_path  # 保存音频路径
                    print("✅ 参考音频上传完成")
                    return True
                else:
                    print("❌ 参考音频上传失败")
                    print(f"步骤1: {'成功' if step1_success else '失败'}")
                    print(f"步骤2: {'成功' if audio_path else '失败'}")
                    return False

            except Exception as e:
                print(f"❌ 参考音频上传异常: {e}")
                return False


if __name__ == '__main__':
    base_url = "http://192.168.50.193:9872"
    ResponseManage = ResponseManage(base_url)









