from core.llm import get_llm, get_llm_ollama, get_llm_qwen3
from core.prompt import get_prompt, get_prompt_ollama
from core.memory import get_session_history
from langchain_core.runnables.history import RunnableWithMessageHistory
llm = get_llm_qwen3()
prompt = get_prompt()
chain = prompt | llm

chat_chain = RunnableWithMessageHistory(chain, get_session_history,input_messages_key="input", history_messages_key="history")