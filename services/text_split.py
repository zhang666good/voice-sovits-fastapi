import requests
import uuid

from services.utils import sse_listen

def split_text(session_hash:str,text:str,base_url: str):
    """文本切分，返回切分后的文本"""
    payload ={
        "data":[text,"按标点符号切"],
        "event_data":None,
        "fn_index":5,
        "trigger_id":0,
        "session_hash":session_hash
    }

    #切分请求提交
    resp = requests.post(f"{base_url}/queue/join?",json=payload)
    #监听sse
    result = sse_listen(session_hash, base_url)
    return result