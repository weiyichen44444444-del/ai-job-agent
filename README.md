# AI Agent 岗位匹配与岗位推荐助手

一个端到端的 AI Agent 求职分析应用。用户可以在网页中粘贴简历文本和岗位 JD，系统会调用 DeepSeek 大模型生成结构化岗位匹配报告，并在匹配度不足时推荐更适合候选人当前背景的岗位方向和转型路径。

项目同时保留规则匹配 fallback 机制：当大模型调用失败或输出解析异常时，系统仍然可以基于技能抽取和经验年限解析返回基础分析结果，保证应用可用性。

## 核心功能

- 提供可交互网页页面，支持输入简历文本和岗位 JD
- 调用 DeepSeek 大模型进行语义分析和求职建议生成
- 使用 Prompt 约束模型输出结构化 JSON
- 返回岗位匹配分数和匹配等级
- 生成候选人画像、目标岗位、匹配技能和缺失技能
- 输出优势分析、差距分析、简历优化建议和面试准备重点
- 当目标岗位匹配度不足时，推荐更适合的岗位方向
- 为候选人生成从当前能力到目标岗位的转型路径
- 保留规则匹配 fallback，提升系统稳定性和容错能力
- 提供 FastAPI Swagger UI，方便调试 API

## 技术栈

- Python
- FastAPI
- Pydantic
- Uvicorn
- DeepSeek API
- LangChain / langchain-openai
- python-dotenv
- HTML / CSS / JavaScript
- Regex 文本信息抽取

## 项目结构

```txt
ai-job-agent/
  app/
    api/
      agent.py
    schemas/
      agent.py
    services/
      agent_service.py
      llm_agent_service.py
    web/
      index.html
      app.js
    main.py
  data/
    sample_resume.txt
    sample_jd.txt
  requirements.txt
  README.md
```

## 环境配置

在项目根目录创建 `.env` 文件：

```env
DEEPSEEK_API_KEY=你的DeepSeekKey
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

不要将 `.env` 上传到 GitHub。

## 启动方式

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务

```bash
uvicorn app.main:app --reload
```

### 3. 打开产品页面

```txt
http://127.0.0.1:8000
```

### 4. 打开 API 文档

```txt
http://127.0.0.1:8000/docs
```

## 核心 API

### AI Agent 分析接口

```http
POST /agent/analyze
```

请求示例：

```json
{
  "resume_text": "我是一名后端开发者，有 2 年 Python 和 FastAPI 接口开发经验，熟悉 SQL、PostgreSQL 和 Docker。我做过一个简历与岗位 JD 匹配的小项目，能够根据技能和经验输出匹配分数和优化建议。",
  "job_description": "我们正在招聘 AI Agent 工程师，要求熟悉 Python、FastAPI、LangChain、OpenAI 兼容大模型 API、Docker、SQL，并具备 3 年以上后端或 AI 应用开发经验。有 Prompt Engineering、Agent 工作流设计和生产级 API 设计经验者优先。"
}
```

返回示例：

```json
{
  "match_score": 62,
  "match_level": "需要补强",
  "summary": "候选人具备 Python、FastAPI、SQL 和 Docker 基础，但距离 AI Agent 工程师岗位仍缺少 LangChain、Agent 工作流和大模型 API 项目经验。",
  "candidate_profile": "候选人更偏向 Python 后端开发背景，具备接口开发和基础工程化经验。",
  "target_role": "AI Agent 工程师",
  "matched_skills": ["Python", "FastAPI", "SQL", "Docker"],
  "missing_skills": ["LangChain", "Prompt Engineering", "Agent 工作流", "大模型 API 集成"],
  "strengths": [
    "具备后端 API 开发经验",
    "熟悉 Python、FastAPI 和数据库相关技术",
    "已有岗位匹配项目基础，可继续升级为 AI Agent 项目"
  ],
  "gaps": [
    "缺少 LangChain 和 Agent 工作流实践",
    "缺少生产级大模型应用设计经验",
    "工作年限低于 JD 要求"
  ],
  "resume_rewrite_tips": [
    "在项目经历中突出 DeepSeek 或 OpenAI 兼容 API 的调用方式和结构化输出设计。",
    "补充 fallback 机制、异常处理和 Prompt 约束模型输出的实现细节。"
  ],
  "interview_focus": [
    "准备解释 LangChain 在项目中的作用",
    "准备说明为什么需要规则 fallback",
    "准备讲清楚结构化 JSON 输出如何保证前端可用"
  ],
  "action_plan": [
    "补充一个 LangChain Agent 工作流模块",
    "为项目增加岗位推荐和转型路径功能",
    "整理 README 和项目截图"
  ],
  "recommended_roles": [
    {
      "role": "Python 后端开发工程师",
      "fit_reason": "候选人的 Python、FastAPI、SQL 和 Docker 经验与后端开发岗位高度相关。",
      "missing_for_role": ["缓存设计", "接口性能优化", "测试覆盖"],
      "next_steps": ["补充 Redis 缓存实践", "为现有接口增加 pytest 测试"]
    },
    {
      "role": "初级 AI 应用开发工程师",
      "fit_reason": "候选人已有后端基础，可以从大模型 API 集成和 AI 应用开发方向切入。",
      "missing_for_role": ["LangChain", "Prompt Engineering", "RAG 项目经验"],
      "next_steps": ["完成一个 LangChain 项目", "补充 DeepSeek API 调用和结构化输出案例"]
    }
  ],
  "career_transition_plan": [
    "先强化 Python 后端项目中的接口设计、数据库和部署能力。",
    "再补充 DeepSeek API、Prompt Engineering 和 LangChain Agent 工作流。",
    "最后将现有岗位匹配项目升级为完整 AI 求职分析产品。"
  ],
  "used_fallback": false
}
```

## 其他 API

### 结构化岗位匹配

```http
POST /agent/match
```

适用于已经结构化的简历和岗位数据。

### 文本规则匹配

```http
POST /agent/match/text
```

适用于不调用大模型的规则匹配 fallback 测试。

### 健康检查

```http
GET /
```

浏览器访问时返回产品页面。

## Agent 工作流

1. 用户输入简历文本和岗位 JD。
2. 后端接收请求并构造 Prompt。
3. DeepSeek Agent 分析简历能力、岗位要求和匹配程度。
4. 系统要求模型返回固定 JSON 结构，保证前端可以稳定渲染。
5. 如果模型调用失败或 JSON 解析失败，系统切换到规则匹配 fallback。
6. 前端展示匹配分数、匹配等级、差距分析、岗位推荐和转型路径。

## Fallback 机制

项目保留了规则匹配模块，用于在大模型不可用时提供基础结果：

- 基于关键词抽取技能
- 解析候选人经验年限
- 解析 JD 最低经验要求
- 计算规则匹配分数
- 输出基础优势、差距和简历优化建议
- 推荐更贴近候选人当前能力的岗位方向

这个设计提升了系统稳定性，也让项目更接近真实业务系统，而不是单纯的大模型调用 demo。

## 简历项目描述

开发 AI Agent 岗位匹配与岗位推荐助手，基于 FastAPI、DeepSeek API、LangChain 和 Pydantic 构建端到端求职分析应用。项目支持用户输入简历文本和岗位 JD，自动生成岗位匹配分数、匹配等级、候选人画像、技能差距、简历优化建议、面试准备重点和行动计划。设计岗位推荐模块，当目标岗位匹配度不足时，基于候选人能力画像推荐更适合的岗位方向，并生成转型路径。同时实现规则匹配 fallback 机制，在大模型调用失败或结构化输出解析异常时仍能返回基础分析结果，提升系统可用性。
