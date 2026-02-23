# Voice-SoVITS-FastAPI

基于FastAPI的语音对话系统，集成了LangChain、ReAct Agent和GPT-SoVITS语音合成技术。

## 🌟 项目特点

- **智能对话**：集成LangChain和ReAct Agent实现智能问答
- **语音合成**：使用GPT-SoVITS进行高质量中文语音合成
- **实时交互**：支持文本到语音的实时转换
- **会话管理**：完善的会话状态管理和内存机制
- **模块化设计**：清晰的代码结构，易于扩展和维护

## 📁 项目结构

```
voice-sovits-fastapi/
├── api/                    # API路由模块
│   ├── audio.py           # 音频相关API
│   ├── chat.py            # 聊天API
│   └── voice.py           # 语音对话API
├── core/                  # 核心组件
│   ├── mcp/              # MCP客户端
│   ├── chain.py          # LangChain链条
│   ├── config.py         # 配置管理
│   ├── llm.py            # 大语言模型配置
│   ├── memory.py         # 会话记忆管理
│   ├── prompt.py         # 提示词模板
│   └── tools/            # 工具模块
├── models/               # 数据模型
│   └── voice_model.py    # 语音模型定义
├── services/             # 业务服务层
│   ├── ResponseManage.py # 响应管理
│   ├── text_split.py     # 文本分割服务
│   ├── tts_service.py    # TTS服务
│   ├── utils.py          # 工具函数
│   └── xxb_36.wav        # 参考音频文件
├── storage/              # 存储目录
├── temp_audio/           # 临时音频文件
├── .env                  # 环境变量配置
├── main.py               # 应用入口
└── test_main.http        # HTTP测试文件
```

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 虚拟环境推荐

### 安装依赖
```bash
pip install -r requirements.txt
```

### 环境配置
在 `.env` 文件中配置必要的API密钥：
```env
LLM_API_KEY="your_api_key_here"
LLM_MODEL_ID="Pro/zai-org/GLM-4.7"
LLM_BASE_URL="https://api.siliconflow.cn/v1/"
```

### 启动服务
```bash
uvicorn main:app --reload
```

服务将在 `http://localhost:8000` 启动

## 🔧 核心功能

### 1. 智能对话 (Chat)
- 基于ReAct Agent的智能问答
- 支持会话历史记忆
- 集成外部工具和MCP服务

### 2. 语音合成 (TTS)
- 使用GPT-SoVITS进行语音合成
- 支持自定义参考音频
- 实时文本到语音转换

### 3. 音频管理
- 音频文件的生成和存储
- 临时文件自动清理
- 音频状态监控

## 📊 API接口

### 主要端点

#### 语音对话
```http
POST /voice_chat_safe
Content-Type: application/json

{
    "text": "你好，今天天气怎么样？",
    "session_id": "unique_session_id"
}
```

#### 聊天接口
```http
POST /chat
Content-Type: application/json

{
    "text": "你的名字是什么？",
    "session_id": "unique_session_id"
}
```

#### 音频获取
```http
GET /audio/{audio_id}
```

#### 状态监控
```http
GET /tts_status
```

## ⚙️ 配置说明

### TTS服务配置
- `base_url`: GPT-SoVITS服务地址
- `session_hash`: 会话标识符
- 参考音频文件路径配置

### LLM配置
- 支持SiliconFlow平台的GLM系列模型
- 可配置温度、最大token等参数

## 🛠️ 开发指南

### 代码规范
- 遵循PEP 8编码规范
- 使用类型注解
- 详细的函数文档字符串

### 测试
```bash
# 运行HTTP测试
curl -X POST "http://localhost:8000/voice_chat_safe" \
     -H "Content-Type: application/json" \
     -d '{"text":"你好","session_id":"test123"}'
```

### 日志查看
```bash
# 查看应用日志
tail -f app.log
```

## 🤝 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 发起Pull Request

## 📄 许可证

MIT License

## 📞 联系方式

如有问题或建议，请提交Issue或联系项目维护者。

## 🔮 未来规划

- [ ] 支持更多语音模型
- [ ] 增加多语言支持
- [ ] 优化对话记忆机制
- [ ] 添加语音识别功能
- [ ] 完善监控和告警系统
