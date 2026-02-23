import os
import uuid

import requests
import json





def sse_listen(session_hash: str, base_url: str):
    """监听队列数据，直到 process_completed 返回"""
    url = f"{base_url}/queue/data?session_hash={session_hash}"
    with requests.get(url, stream=True) as r:
        for line in r.iter_lines(decode_unicode=True):
            if not line.strip() or not line.startswith("data:"):
                continue
            data = json.loads(line.replace("data:",""))
            if data.get("msg") == "process_completed":
                print("sse工具")
                print(data)
                return data["output"]["data"]

def select_gpt_model(session_hash:str,base_url: str):

    url = f"{base_url}/queue/join?"
    payload = {
        "data": ["GPT_weights_v2Pro/xxb-e30.ckpt"],
        "event_data": None,
        "fn_index": 4,
        "trigger_id": 5,
        "session_hash": session_hash
    }
    try:
      response =  requests.post(url, json=payload)
      if response.status_code == 200:
          return get_event_id( response)

    except:
      return "选择GPT模型异常"


def get_event_id(resp: requests.Response):
    return resp.json()["event_id"]

def select_sovits_model(session_hash:str,base_url: str):
    url = f"{base_url}/queue/join?"
    payload = {
        "data": ["SoVITS_weights_v2Pro/xxb_e20_s1900.pth","中文","中文"],
        "event_data": None,
        "fn_index": 3,
        "trigger_id": 6,
        "session_hash": session_hash
    }
    try:
      response =  requests.post(url, json=payload)
      if response.status_code == 200:
          return "选择SoVITS模型成功"

    except:
      return "选择SoVITS模型异常"

def get_info_data(session_hash:str,base_url: str,):
    url = f"{base_url}/queue/data?session_hash={session_hash}"
    response = requests.get(url)
    return response.json()["data"]


def upload_wav_ck_1(upload_id:str,base_url: str,):
    url = f"{base_url}/upload_progress?upload_id={upload_id}"

    response = requests.get(url,headers={"Content-Type": "application/json","Accept": "text/event-stream"})

def upload_wav_ck_2(upload_id:str,base_url: str):
    ck_wav_path =""
    url = f"{base_url}/upload?upload_id={upload_id}"
    file_path = "D:\\code\python\langchain_learn\\voice-sovits-fastapi\\services\\xxb_36.wav"


    with open(file_path, "rb") as f:
        files={
            "files": (file_path, f, "audio/wav")
        }
        response = requests.post(url, files=files)
        print("上传文件状态码\n")
        print(response.status_code )
        ck_wav_path = response.json()[0]
    print("参考音频路径" + ck_wav_path)



def jump_to_tl(session_hash,text: str, base_url: str):
    url = f"{base_url}/queue/join?"
    payload={
  "data": [
    "GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large",
    "GPT_SoVITS/pretrained_models/chinese-hubert-base",
    "0",
    "GPT_weights_v2Pro/xxb-e30.ckpt",
    "SoVITS_weights_v2Pro/xxb_e20_s1900.pth",

  ],
  "event_data": None,
  "fn_index": 25,
  "trigger_id": 219,
  "session_hash": session_hash
}
    response = requests.post(url, json=payload)
    result = get_info_data(session_hash,base_url)
    if "TTS推理WebUI已开启" in result:

        return True
    else:
        print("TTS推理WebUI未开启")
        return False






