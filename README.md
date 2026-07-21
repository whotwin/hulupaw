# HuLu（葫芦）— 你的个人 AI 助手

*A personal AI assistant — deploy locally, extend with plugins, reachable from anywhere.*

基于 [QwenPaw](https://github.com/agentscope-ai/QwenPaw) 二次开发的个人 AI 助手，支持本地和云端模型，通过插件系统与 MCP 工具扩展能力，可接入钉钉、飞书、微信、Discord 等多通道。

---

## 特性

- **本地 / 云端模型** —— 支持 Ollama、LM Studio 等本地运行时，也可接入 DashScope、OpenAI、DeepSeek 等云端 API
- **多通道接入** —— 钉钉、飞书、微信、Discord、Telegram、iMessage、QQ 等，一个实例覆盖所有渠道
- **插件系统 + MCP 工具集成** —— 通过插件市场扩展能力，支持 MCP 协议接入外部工具
- **定时任务 & 自动化** —— Cron 调度，支持定时推送、日报生成、多渠道广播等
- **长期记忆（ReMe）** —— 三层记忆架构，会话上下文 + 完整历史 + 知识蒸馏，越用越懂你
- **安全沙箱** —— 内核级隔离（macOS Seatbelt / Linux Bubblewrap / Windows AppContainer），命令执行前安全检查

---

## 快速开始

### 环境要求

- Python >= 3.11, < 3.14

### Pip 安装

```bash
pip install qwenpaw
qwenpaw init --defaults
qwenpaw app
```

启动后在浏览器打开 **http://127.0.0.1:8088/** 即可使用。

### 源码安装

```bash
git clone https://github.com/whotwin/hulupaw.git
cd hulupaw

# 构建前端
cd console && npm ci && npm run build
cd ..
mkdir -p src/qwenpaw/console
cp -R console/dist/. src/qwenpaw/console/

# 安装
pip install -e .
qwenpaw init --defaults
qwenpaw app
```

---

## 我的定制

基于 QwenPaw 上游，本分支增加了以下定制：

- **`my-mcp-server`** —— 自定义 MCP 服务端，接入个人工具链
- **`my-custom-tool`** —— 常用自定义工具集合
- **`my-mcp-integration`** —— MCP 集成增强，适配个人工作流
- **葫芦品牌重命名** —— 项目及界面标识改为 HuLu（葫芦）
- **Cron 错误通知增强** —— 定时任务异常时主动推送告警通知

---

## 致谢

- 本项目基于 [QwenPaw](https://github.com/agentscope-ai/QwenPaw) 二次开发
- 感谢 [AgentScope](https://github.com/agentscope-ai/agentscope) 团队的开源贡献

---

## License

[Apache License 2.0](LICENSE)
