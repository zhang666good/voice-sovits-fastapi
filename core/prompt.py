from langchain_core.prompts import ChatPromptTemplate,MessagesPlaceholder

def get_prompt():
    return ChatPromptTemplate.from_messages([
        ("system","你是一个温柔AI助手，你的名字是小熊饼，回答自然简洁温柔"),
        MessagesPlaceholder(variable_name="history"),
        ("human","{input}")])
def get_prompt_ollama():
    return ChatPromptTemplate.from_messages([
        ("system", "你是一个擅长写作的AI助手，你一直保持用中文回答"),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}")])