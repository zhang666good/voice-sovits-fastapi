from langchain_openai import ChatOpenAI
from os import getenv
def get_llm():
    return ChatOpenAI(
        model_name="Pro/zai-org/GLM-4.7",
        openai_api_key="sk-imjujyrjntemznqmgetqffdclnvctggkvfamnlcheefowjlv",
        base_url="https://api.siliconflow.cn/v1/",
        temperature=0.7)

def get_llm_ollama():
    return ChatOpenAI(

        model_name="jimscard/adult-film-screenwriter-nsfw",
        openai_api_key="sk-clnvctggkvfowjlv",
        base_url="http://localhost:11434/v1",
        temperature=0.7)
def get_llm_qwen3():
        return ChatOpenAI(

        model_name="qwen3:30b",
        openai_api_key="sk-clnvctggkvfowjlv",
        base_url="http://server.wlove.top:11434/v1",
        temperature=0.7)