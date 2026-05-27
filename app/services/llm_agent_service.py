import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.schemas.agent import AgentAnalysisRequest, AgentAnalysisResult
from app.services.agent_service import match_text_resume_to_job


load_dotenv()


def get_deepseek_llm() -> ChatOpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is not configured")

    return ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model,
        temperature=0.2,
    )


def build_analysis_prompt(request: AgentAnalysisRequest) -> str:
    return f"""
你是一个 AI Agent 岗位匹配助手。

你的任务是分析候选人简历和岗位 JD，判断候选人与目标岗位的匹配程度，并给出可执行的简历优化建议、面试准备建议和更适合的岗位推荐。

请严格遵守以下要求：
1. 只返回合法 JSON，不要返回 Markdown，不要使用 ```json 代码块。
2. 不要在 JSON 外输出任何解释。
3. JSON 字段名必须使用英文。
4. JSON 字段值必须全部使用中文，包括 summary、skills、strengths、gaps、tips 等数组内容。
5. match_score 必须是 0 到 100 的整数。
6. match_level 必须从“强匹配”“可投递”“需要补强”“不建议直接投递”中选择一个。
7. 如果候选人与目标岗位匹配度不足，recommended_roles 必须推荐 2 到 3 个更适合候选人当前背景的岗位方向。
8. 建议必须具体、可执行，不能只写“提升能力”这种空泛内容。

返回 JSON 必须使用以下结构：
{{
  "match_score": 0,
  "match_level": "",
  "summary": "",
  "candidate_profile": "",
  "target_role": "",
  "matched_skills": [],
  "missing_skills": [],
  "strengths": [],
  "gaps": [],
  "resume_rewrite_tips": [],
  "interview_focus": [],
  "action_plan": [],
  "recommended_roles": [
    {{
      "role": "",
      "fit_reason": "",
      "missing_for_role": [],
      "next_steps": []
    }}
  ],
  "career_transition_plan": []
}}

评分规则：
- 重点考虑必备技能、项目经验、工作年限、岗位相关性。
- 如果简历中缺少岗位关键技能，需要在 missing_skills 和 gaps 中体现。
- resume_rewrite_tips 应该告诉候选人如何具体修改简历。
- interview_focus 应该告诉候选人面试前重点准备什么。
- action_plan 应该给出短期可执行的学习或项目补强步骤。
- recommended_roles 应该基于候选人当前简历能力推荐岗位，而不是只推荐目标岗位。
- career_transition_plan 应该说明从当前能力到目标岗位需要补齐的路径。
- match_level 规则：80-100 为“强匹配”，65-79 为“可投递”，50-64 为“需要补强”，0-49 为“不建议直接投递”。

候选人简历：
{request.resume_text}

岗位 JD：
{request.job_description}
""".strip()


def parse_json_content(content: str) -> dict:
    cleaned = content.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned.removeprefix("```json").strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```").strip()
    if cleaned.endswith("```"):
        cleaned = cleaned.removesuffix("```").strip()

    return json.loads(cleaned)


def get_match_level(score: int) -> str:
    if score >= 80:
        return "强匹配"
    if score >= 65:
        return "可投递"
    if score >= 50:
        return "需要补强"
    return "不建议直接投递"


def build_fallback_recommended_roles(fallback_score: int) -> list[dict]:
    if fallback_score >= 80:
        return [
            {
                "role": "AI 应用开发工程师",
                "fit_reason": "候选人已经具备后端 API、Python 和工程化基础，可以继续投递 AI 应用开发方向。",
                "missing_for_role": ["LangChain 深度实践", "RAG 项目经验"],
                "next_steps": ["补充一个 LangChain 或 RAG 项目", "在简历中突出大模型 API 集成经验"],
            },
            {
                "role": "后端开发工程师",
                "fit_reason": "候选人的 Python、FastAPI、SQL 和 Docker 经验与后端开发岗位高度相关。",
                "missing_for_role": ["缓存设计", "接口性能优化"],
                "next_steps": ["补充 Redis 缓存实践", "量化接口性能或稳定性指标"],
            },
        ]

    return [
        {
            "role": "Python 后端开发工程师",
            "fit_reason": "候选人的 Python、FastAPI、SQL 和 Docker 经验更贴近后端开发岗位。",
            "missing_for_role": ["高并发接口设计", "测试覆盖"],
            "next_steps": ["补充 FastAPI + PostgreSQL 项目案例", "加入 pytest 测试和 Docker 部署说明"],
        },
        {
            "role": "初级 AI 应用开发工程师",
            "fit_reason": "候选人已有后端基础，可以从 AI API 集成和应用层开发切入。",
            "missing_for_role": ["LangChain", "Prompt Engineering", "Agent 工作流"],
            "next_steps": ["完成一个 DeepSeek 或 OpenAI 兼容 API 项目", "学习 LangChain chain、tool 和 structured output"],
        },
        {
            "role": "API 开发工程师",
            "fit_reason": "候选人的 FastAPI 和 SQL 能力适合负责业务接口、数据接口和后台服务开发。",
            "missing_for_role": ["接口鉴权", "日志监控", "部署经验"],
            "next_steps": ["为项目增加鉴权和日志", "补充部署到云服务器或容器环境的经历"],
        },
    ]


def analyze_resume_with_agent(request: AgentAnalysisRequest) -> AgentAnalysisResult:
    try:
        llm = get_deepseek_llm()
        prompt = build_analysis_prompt(request)
        response = llm.invoke(prompt)

        content = response.content
        if isinstance(content, list):
            content = "".join(str(item) for item in content)

        parsed = parse_json_content(content)
        return AgentAnalysisResult(**parsed)

    except Exception:
        fallback = match_text_resume_to_job(request)
        return AgentAnalysisResult(
            match_score=fallback.score,
            match_level=get_match_level(fallback.score),
            summary=fallback.summary,
            candidate_profile="当前结果由规则匹配兜底生成，基于简历文本和岗位 JD 提取技能与经验信息。",
            target_role="目标岗位",
            matched_skills=fallback.strengths,
            missing_skills=fallback.gaps,
            strengths=fallback.strengths,
            gaps=fallback.gaps,
            resume_rewrite_tips=fallback.resume_rewrite_tips,
            interview_focus=[
                "围绕缺失技能准备学习计划，并补充能证明相关能力的项目案例。"
            ],
            action_plan=fallback.suggestions,
            recommended_roles=build_fallback_recommended_roles(fallback.score),
            career_transition_plan=[
                "先保留当前后端开发优势，在简历中强化 Python、FastAPI、SQL 和 Docker 项目证据。",
                "补充 LangChain、Prompt Engineering 和 Agent 工作流项目，逐步向 AI Agent 工程师方向转型。",
                "将现有岗位匹配项目包装成端到端 AI 应用，突出大模型调用、结构化输出和 fallback 稳定性设计。",
            ],
            used_fallback=True,
        )
