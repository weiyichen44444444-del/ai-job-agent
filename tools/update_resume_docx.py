import shutil
import zipfile
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W_NS}
ET.register_namespace("w", W_NS)


SOURCE = Path("resume_original.docx")
OUTPUT = Path("许金鋈_AI_Agent应用开发实习_简历_修改版.docx")


REPLACEMENTS = {
    7: "Python 与后端开发：熟悉 Python、FastAPI、Pydantic 与 RESTful API 设计，能够完成路由分层、请求/响应模型、接口文档、静态页面挂载和本地服务调试。",
    8: "AI 应用开发：已完成 RAG 知识库问答和 AI Agent 求职分析两个端到端项目，熟悉 DeepSeek API、LangChain / langchain-openai、Prompt 约束结构化 JSON 输出和异常兜底处理。",
    9: "文本分析与检索：能够使用文档解析、chunk 切分、Top-K 检索、关键词匹配、经验年限解析和评分逻辑完成知识库问答或简历/JD 匹配任务。",
    10: "工程工具：熟悉 Uvicorn、python-dotenv、requests、python-docx、pypdf、HTML/CSS/JavaScript、Streamlit 等工具，能够完成接口联调、前端演示和 README 整理。",
    11: "数据库与算法基础：熟悉 MySQL 查询和常见机器学习算法，了解 KNN、逻辑回归、K-Means、DBSCAN、PCA、交叉验证等基础概念。",
    22: "具备从数据科学背景转向 AI 应用开发的项目实践，已完成 RAG 知识库问答和 AI Agent 求职分析两个可本地演示项目，能够从后端接口到前端页面完整落地。",
    23: "能够讲清楚文档解析、chunk 检索、上下文构造、大模型调用、Prompt 结构化输出、规则 fallback、岗位推荐和结果前端渲染等关键链路。",
    24: "后续计划继续补充 LangChain 工具调用、Agent 工作流编排、RAG 向量库检索、测试覆盖和部署实践，增强 AI 应用工程化能力。",
}


PROJECT_TEXT = [
    "企业级知识库智能问答系统 | FastAPI + Streamlit + DeepSeek API + RAG    2026.05",
    "项目描述：面向企业制度文档搭建知识库问答系统，支持上传 TXT、DOCX、PDF 文档，自动完成文本解析、chunk 切分、本地索引构建、Top-K 片段召回，并调用 DeepSeek API 生成带引用来源的回答。",
    "使用 FastAPI 设计健康检查、文档上传、文档列表、内容读取、chunk 查看、文档删除、知识库检索和智能问答等接口；基于 python-docx 和 pypdf 完成 Word/PDF 文本解析。",
    "实现基于词频向量和余弦相似度的 Top-K 检索逻辑，将相关片段作为上下文传入大模型，并返回 filename、chunk_id、content、score 等来源信息，降低纯大模型回答的幻觉风险。",
    "使用 Streamlit 搭建前端演示页面，支持文档上传、知识库管理、问题输入、答案展示和引用来源展开查看；复盘中明确 Embedding、FAISS/Chroma、对话历史和权限控制等优化方向。",
    "AI Agent 岗位匹配与求职分析助手 | FastAPI + DeepSeek API + LangChain + Pydantic    2026.05",
    "项目描述：面向求职场景开发 AI Agent 应用，支持输入简历文本和岗位 JD，自动生成岗位匹配分数、匹配等级、候选人画像、技能差距、简历优化建议、面试准备重点、岗位推荐和转型路径。",
    "使用 FastAPI 搭建后端服务，设计 /agent/analyze、/agent/match、/agent/match/text 等接口，并通过 Pydantic 定义请求体、响应体和推荐岗位等结构化数据模型。",
    "接入 DeepSeek API，并基于 LangChain ChatOpenAI 封装模型调用；通过 Prompt 明确 JSON 字段、评分规则、中文输出和岗位推荐逻辑，提升前端渲染稳定性。",
    "实现模型输出清洗与 JSON 解析流程，在 API Key 缺失、模型调用失败或结构化解析异常时自动切换到规则匹配 fallback；开发 HTML/CSS/JavaScript 页面展示匹配分数、技能标签、岗位推荐、行动计划和转型路径。",
]


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.findall(".//w:t", NS))


def set_paragraph_text(paragraph: ET.Element, text: str) -> None:
    text_nodes = paragraph.findall(".//w:t", NS)
    if not text_nodes:
        run = ET.SubElement(paragraph, f"{{{W_NS}}}r")
        node = ET.SubElement(run, f"{{{W_NS}}}t")
        node.text = text
        return

    text_nodes[0].text = text
    text_nodes[0].set(f"{{{XML_NS}}}space", "preserve")
    for node in text_nodes[1:]:
        node.text = ""


def clone_with_text(template: ET.Element, text: str) -> ET.Element:
    paragraph = deepcopy(template)
    set_paragraph_text(paragraph, text)
    return paragraph


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(f"Missing source DOCX: {SOURCE}")

    shutil.copyfile(SOURCE, OUTPUT)

    with zipfile.ZipFile(SOURCE, "r") as zin:
        entries = {info.filename: zin.read(info.filename) for info in zin.infolist()}
        infos = zin.infolist()

    root = ET.fromstring(entries["word/document.xml"])
    body = root.find("w:body", NS)
    paragraphs = root.findall(".//w:p", NS)

    for index, text in REPLACEMENTS.items():
        set_paragraph_text(paragraphs[index], text)

    original_project_nodes = paragraphs[13:21]
    title_template = original_project_nodes[0]
    bullet_template = original_project_nodes[2]

    new_project_nodes = []
    for i, text in enumerate(PROJECT_TEXT):
        template = title_template if i in {0, 5} else bullet_template
        new_project_nodes.append(clone_with_text(template, text))

    body_children = list(body)
    start = body_children.index(original_project_nodes[0])
    end = body_children.index(original_project_nodes[-1]) + 1
    body_children[start:end] = new_project_nodes

    body[:] = body_children
    entries["word/document.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    with zipfile.ZipFile(OUTPUT, "w") as zout:
        for info in infos:
            data = entries[info.filename]
            zout.writestr(info, data)

    print(OUTPUT.resolve())


if __name__ == "__main__":
    main()
