import re

from app.schemas.agent import JobInput, MatchResult, ResumeInput, TextMatchRequest


def match_resume_to_job(resume: ResumeInput, job: JobInput) -> MatchResult:
    resume_skills = set(skill.lower() for skill in resume.skills)
    required_skills = set(skill.lower() for skill in job.required_skills)
    preferred_skills = set(skill.lower() for skill in job.preferred_skills)

    matched_required = sorted(resume_skills & required_skills)
    matched_preferred = sorted(resume_skills & preferred_skills)
    missing_required = sorted(required_skills - resume_skills)

    required_score = 60 if not required_skills else int(
        len(matched_required) / len(required_skills) * 60
    )
    preferred_score = 25 if not preferred_skills else int(
        len(matched_preferred) / len(preferred_skills) * 25
    )
    experience_score = 15 if resume.experience_years >= job.min_experience_years else 0

    total_score = required_score + preferred_score + experience_score

    strengths = []
    if matched_required:
        strengths.append(f"已匹配岗位必备技能：{', '.join(matched_required)}")
    if matched_preferred:
        strengths.append(f"已匹配岗位加分技能：{', '.join(matched_preferred)}")
    if resume.experience_years >= job.min_experience_years:
        strengths.append("候选人经验年限满足岗位最低要求")

    gaps = []
    if missing_required:
        gaps.append(f"缺少岗位必备技能：{', '.join(missing_required)}")
    if resume.experience_years < job.min_experience_years:
        gaps.append(
            f"还需要补足 {job.min_experience_years - resume.experience_years} 年相关经验"
        )

    suggestions = []
    if missing_required:
        suggestions.append(f"优先补强这些技能：{', '.join(missing_required[:3])}")
    if not matched_preferred and preferred_skills:
        suggestions.append("补充至少一项岗位加分技能，提升简历竞争力")
    if total_score < 70:
        suggestions.append("重写简历摘要，突出与目标岗位直接相关的项目经验")

    resume_rewrite_tips = []
    if matched_required:
        resume_rewrite_tips.append(
            f"在项目经历中突出 {', '.join(matched_required[:3])} 的实际使用场景和成果。"
        )
    if missing_required:
        resume_rewrite_tips.append(
            f"为缺失技能补充项目证据或学习进展：{', '.join(missing_required[:3])}。"
        )
    if resume.experience_years < job.min_experience_years:
        resume_rewrite_tips.append(
            "强调项目深度、个人负责范围和可量化结果，弥补经验年限不足。"
        )
    if not resume_rewrite_tips:
        resume_rewrite_tips.append(
            "根据目标岗位名称和核心技能重写简历摘要，提高岗位相关性。"
        )

    summary = f"{resume.name} 与 {job.title} 的匹配分数为 {total_score}/100。"

    return MatchResult(
        score=total_score,
        summary=summary,
        strengths=strengths,
        gaps=gaps,
        suggestions=suggestions,
        resume_rewrite_tips=resume_rewrite_tips,
    )


KNOWN_SKILLS = [
    "python",
    "fastapi",
    "sql",
    "machine learning",
    "openai api",
    "langchain",
    "docker",
    "aws",
    "react",
    "typescript",
    "postgresql",
    "redis",
]


def extract_skills(text: str) -> list[str]:
    normalized_text = text.lower()
    return [
        skill
        for skill in KNOWN_SKILLS
        if skill in normalized_text
    ]


def extract_job_title(job_description: str) -> str:
    normalized_text = job_description.lower()

    if "ai agent 工程师" in normalized_text:
        return "AI Agent 工程师"
    if "后端开发" in normalized_text:
        return "后端开发工程师"
    if "ai agent engineer" in normalized_text:
        return "AI Agent Engineer"
    if "backend developer" in normalized_text:
        return "Backend Developer"
    if "machine learning engineer" in normalized_text:
        return "Machine Learning Engineer"
    if "data scientist" in normalized_text:
        return "Data Scientist"

    return "目标岗位"


def extract_min_experience_years(job_description: str) -> int:
    patterns = [
        r"(\d+)\+?\s*years? of experience",
        r"(\d+)\+?\s*years? experience",
        r"minimum of (\d+)\+?\s*years?",
    ]

    normalized_text = job_description.lower()

    for pattern in patterns:
        match = re.search(pattern, normalized_text)
        if match:
            return int(match.group(1))

    return 1


def extract_candidate_experience_years(resume_text: str) -> int:
    patterns = [
        r"(\d+)\+?\s*年.*经验",
        r"(\d+)\+?\s*years? of experience",
        r"(\d+)\+?\s*years? experience",
    ]

    normalized_text = resume_text.lower()

    for pattern in patterns:
        match = re.search(pattern, normalized_text)
        if match:
            return int(match.group(1))

    return 0


def match_text_resume_to_job(request: TextMatchRequest) -> MatchResult:
    resume_skills = extract_skills(request.resume_text)
    job_skills = extract_skills(request.job_description)

    resume = ResumeInput(
        name="候选人",
        skills=resume_skills,
        experience_years=extract_candidate_experience_years(request.resume_text),
        target_role="AI Agent 工程师",
    )

    job = JobInput(
        title=extract_job_title(request.job_description),
        required_skills=job_skills,
        preferred_skills=[],
        min_experience_years=extract_min_experience_years(request.job_description),
    )

    return match_resume_to_job(resume, job)
