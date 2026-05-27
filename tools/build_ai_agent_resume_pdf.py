from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
OUT_PDF = ROOT / "许金鋈_AI_Agent开发实习_第二模板版.pdf"
QA_DIR = ROOT / "qa_resume_pages"

FONT_DIR = Path(r"C:\Windows\Fonts")
FONT_BODY = FONT_DIR / "msyh.ttc"
FONT_BOLD = FONT_DIR / "msyhbd.ttc"


W, H = 595, 842  # A4 points
M = 28
SIDEBAR_W = 168
GAP = 18
MAIN_X = M + SIDEBAR_W + GAP
MAIN_W = W - MAIN_X - M

COL_BG = (0.92, 0.93, 0.94)
ACCENT = (0.18, 0.34, 0.48)
TEXT = (0.08, 0.09, 0.10)
MUTED = (0.33, 0.36, 0.39)
LINE = (0.74, 0.78, 0.80)


def add_font(page):
    page.insert_font(fontname="msyh", fontfile=str(FONT_BODY))
    page.insert_font(fontname="msyhbd", fontfile=str(FONT_BOLD))


def textbox(page, rect, text, size=8.2, font="msyh", color=TEXT, align=0, lineheight=1.12):
    return page.insert_textbox(
        pymupdf.Rect(rect),
        text,
        fontsize=size,
        fontname=font,
        color=color,
        align=align,
        lineheight=lineheight,
    )


def sidebar(page, continued=False):
    page.draw_rect(pymupdf.Rect(0, 0, M + SIDEBAR_W, H), color=COL_BG, fill=COL_BG)
    page.draw_line((M + SIDEBAR_W, 0), (M + SIDEBAR_W, H), color=LINE, width=0.8)
    add_font(page)

    y = 48
    if not continued:
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 35), "许金鋈", size=22, font="msyhbd", color=ACCENT)
        y += 38
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 35), "AI Agent 应用开发实习\nRAG 应用开发 | Python / FastAPI", size=8.3, font="msyhbd", color=TEXT, lineheight=1.2)
        y += 58

        side_section(page, "个人信息", y)
        y += 22
        for label, value in [
            ("电话", "15167446949"),
            ("邮箱", "15167446949@qq.com"),
            ("性别", "男"),
            ("年龄", "23岁"),
            ("政治面貌", "群众"),
        ]:
            textbox(page, (M, y, M + 36, y + 14), label, size=7.5, font="msyhbd", color=MUTED)
            textbox(page, (M + 38, y, M + SIDEBAR_W - 12, y + 18), value, size=7.5, color=TEXT)
            y += 18

        y += 12
        side_section(page, "教育背景", y)
        y += 23
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 16), "2022.09 - 2026.07", size=7.5, color=MUTED)
        y += 15
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 40), "江西科技大学\n数据科学与大数据技术（本科）", size=8.3, font="msyhbd", color=TEXT, lineheight=1.25)
        y += 50
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 74), "主修课程：Python、Java、MySQL、Linux、数据结构、机器学习、深度学习、Hadoop、Scala、计算机网络等。", size=7.2, color=TEXT, lineheight=1.22)
        y += 88
    else:
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 32), "许金鋈", size=19, font="msyhbd", color=ACCENT)
        y += 42

    side_section(page, "核心能力", y)
    y += 24
    skills = [
        "Python / FastAPI / Pydantic",
        "RAG 文档解析、chunk 切分、Top-K 检索",
        "DeepSeek API / LangChain / Prompt",
        "JSON 结构化输出与 fallback 兜底",
        "HTML / CSS / JavaScript / Streamlit",
        "MySQL 与机器学习基础",
    ]
    for item in skills:
        textbox(page, (M, y, M + SIDEBAR_W - 12, y + 24), "• " + item, size=7.3, color=TEXT, lineheight=1.12)
        y += 26

    footer = "细心从每一个细节开始\nPersonal resume"
    textbox(page, (M, H - 72, M + SIDEBAR_W - 12, H - 24), footer, size=7.2, color=MUTED, align=0, lineheight=1.25)


def side_section(page, title, y):
    page.draw_rect(pymupdf.Rect(M, y, M + SIDEBAR_W - 14, y + 14), color=ACCENT, fill=ACCENT)
    textbox(page, (M + 6, y + 1.5, M + SIDEBAR_W - 16, y + 15), title, size=8, font="msyhbd", color=(1, 1, 1))


def section_title(page, title, y):
    textbox(page, (MAIN_X, y, MAIN_X + MAIN_W, y + 18), title, size=12, font="msyhbd", color=ACCENT)
    page.draw_line((MAIN_X, y + 19), (MAIN_X + MAIN_W, y + 19), color=ACCENT, width=0.8)
    return y + 27


def para(page, text, y, size=8.2, height=44, bold=False, color=TEXT):
    textbox(page, (MAIN_X, y, MAIN_X + MAIN_W, y + height), text, size=size, font="msyhbd" if bold else "msyh", color=color, lineheight=1.18)
    return y + height + 3


def bullet(page, text, y, height=31, size=7.7):
    textbox(page, (MAIN_X, y, MAIN_X + 10, y + 14), "•", size=8.5, font="msyhbd", color=ACCENT)
    textbox(page, (MAIN_X + 13, y, MAIN_X + MAIN_W, y + height), text, size=size, color=TEXT, lineheight=1.16)
    return y + height + 2


def project_title(page, title, date, y):
    textbox(page, (MAIN_X, y, MAIN_X + MAIN_W - 76, y + 30), title, size=8.2, font="msyhbd", color=TEXT, lineheight=1.1)
    textbox(page, (MAIN_X + MAIN_W - 96, y, MAIN_X + MAIN_W, y + 18), date, size=7.4, font="msyhbd", color=ACCENT, align=2)
    return y + 31


def build():
    doc = pymupdf.open()

    page = doc.new_page(width=W, height=H)
    sidebar(page)
    y = 42
    y = section_title(page, "专业技能", y)
    for item in [
        "Python 与后端开发：熟悉 Python、FastAPI、Pydantic 与 RESTful API 设计，能够完成路由分层、请求/响应模型、接口文档、静态页面挂载和本地服务调试。",
        "AI 应用开发：已完成 RAG 知识库问答和 AI Agent 求职分析两个端到端项目，熟悉 DeepSeek API、LangChain / langchain-openai、Prompt 约束结构化 JSON 输出和异常兜底处理。",
        "文本分析与检索：能够使用文档解析、chunk 切分、Top-K 检索、关键词匹配、经验年限解析和评分逻辑完成知识库问答或简历/JD 匹配任务。",
        "工程工具：熟悉 Uvicorn、python-dotenv、requests、python-docx、pypdf、HTML/CSS/JavaScript、Streamlit 等工具，能够完成接口联调、前端演示和 README 整理。",
        "数据库与算法基础：熟悉 MySQL 查询和常见机器学习算法，了解 KNN、逻辑回归、K-Means、DBSCAN、PCA、交叉验证等基础概念。",
    ]:
        y = bullet(page, item, y, height=34)

    y += 6
    y = section_title(page, "项目经验", y)
    y = project_title(page, "企业级知识库智能问答系统 | FastAPI + Streamlit + DeepSeek API + RAG", "2026.04 - 2026.05", y)
    y = para(page, "项目描述：面向企业制度文档搭建知识库问答系统，支持上传 TXT、DOCX、PDF 文档，自动完成文本解析、chunk 切分、本地索引构建、Top-K 片段召回，并调用 DeepSeek API 生成带引用来源的回答。", y, size=7.7, height=38)
    for item in [
        "使用 FastAPI 设计文档上传、文档列表、内容读取、chunk 查看、知识库检索和智能问答等接口；基于 python-docx 和 pypdf 完成 Word/PDF 文本解析。",
        "实现基于词频向量和余弦相似度的 Top-K 检索，将相关片段作为上下文传入大模型，并返回 filename、chunk_id、content、score 等来源信息，降低纯大模型回答的幻觉风险。",
        "使用 Streamlit 搭建前端演示页面，支持文档上传、知识库管理、问题输入、答案展示和引用来源展开查看；复盘中明确 Embedding、FAISS/Chroma、对话历史和权限控制等优化方向。",
    ]:
        y = bullet(page, item, y, height=37)

    y += 8
    y = project_title(page, "AI Agent 岗位匹配与求职分析助手 | FastAPI + DeepSeek API + LangChain + Pydantic", "2026.05 - 2026.06", y)
    y = para(page, "项目描述：面向求职场景开发 AI Agent 应用，支持输入简历文本和岗位 JD，自动生成岗位匹配分数、匹配等级、候选人画像、技能差距、简历优化建议、面试准备重点、岗位推荐和转型路径。", y, size=7.7, height=40)
    for item in [
        "使用 FastAPI 搭建后端服务，设计 /agent/analyze、/agent/match、/agent/match/text 等接口，并通过 Pydantic 定义请求体、响应体和推荐岗位等结构化数据模型。",
        "接入 DeepSeek API，并基于 LangChain ChatOpenAI 封装模型调用；通过 Prompt 明确 JSON 字段、评分规则、中文输出和岗位推荐逻辑，提升前端渲染稳定性。",
        "实现模型输出清洗与 JSON 解析流程，在 API Key 缺失、模型调用失败或结构化解析异常时自动切换到规则匹配 fallback；开发 HTML/CSS/JavaScript 页面展示匹配分数、技能标签、岗位推荐、行动计划和转型路径。",
    ]:
        y = bullet(page, item, y, height=39)

    page2 = doc.new_page(width=W, height=H)
    sidebar(page2, continued=True)
    y = 48
    y = section_title(page2, "求职亮点", y)
    for item in [
        "具备从数据科学背景转向 AI 应用开发的项目实践，已完成 RAG 知识库问答和 AI Agent 求职分析两个可本地演示项目，能够从后端接口到前端页面完整落地。",
        "能够讲清楚文档解析、chunk 检索、上下文构造、大模型调用、Prompt 结构化输出、规则 fallback、岗位推荐和结果前端渲染等关键链路。",
        "后续计划继续补充 LangChain 工具调用、Agent 工作流编排、RAG 向量库检索、测试覆盖和部署实践，增强 AI 应用工程化能力。",
    ]:
        y = bullet(page2, item, y, height=36, size=8)

    y += 10
    y = section_title(page2, "岗位匹配关键词", y)
    keywords = [
        "AI Agent 应用开发", "RAG 知识库问答", "FastAPI 后端接口", "DeepSeek API",
        "LangChain", "Prompt Engineering", "结构化 JSON 输出", "规则 fallback",
        "简历/JD 匹配", "前端演示页面", "文档解析", "Top-K 检索",
    ]
    x, row_y = MAIN_X, y
    for kw in keywords:
        width = min(140, max(66, len(kw) * 4.9 + 24))
        if x + width > MAIN_X + MAIN_W:
            x = MAIN_X
            row_y += 25
        page2.draw_rect(pymupdf.Rect(x, row_y, x + width, row_y + 17), color=(0.80, 0.86, 0.89), fill=(0.95, 0.97, 0.98))
        textbox(page2, (x + 5, row_y + 2, x + width - 3, row_y + 16), kw, size=6.5, font="msyhbd", color=ACCENT)
        x += width + 8
    y = row_y + 42

    y = section_title(page2, "补充说明", y)
    y = para(page2, "目标岗位：AI Agent 应用开发实习、RAG 应用开发实习、Python / FastAPI 后端实习。当前简历重点突出可演示项目、接口工程能力、大模型调用链路和后续工程化学习方向。", y, size=8, height=48)

    doc.save(OUT_PDF, garbage=4, deflate=True)

    QA_DIR.mkdir(exist_ok=True)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4), alpha=False)
        pix.save(QA_DIR / f"page-{i+1}.png")

    print(OUT_PDF)
    for img in sorted(QA_DIR.glob("page-*.png")):
        print(img)


if __name__ == "__main__":
    build()
