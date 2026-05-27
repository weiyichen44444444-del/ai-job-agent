from pydantic import BaseModel


class ResumeInput(BaseModel):
    name: str
    skills: list[str]
    experience_years: int
    target_role: str


class JobInput(BaseModel):
    title: str
    required_skills: list[str]
    preferred_skills: list[str]
    min_experience_years: int


class TextMatchRequest(BaseModel):
    resume_text: str
    job_description: str


class AgentAnalysisRequest(BaseModel):
    resume_text: str
    job_description: str


class MatchRequest(BaseModel):
    resume: ResumeInput
    job: JobInput


class MatchResult(BaseModel):
    score: int
    summary: str
    strengths: list[str]
    gaps: list[str]
    suggestions: list[str]
    resume_rewrite_tips: list[str]


class RecommendedRole(BaseModel):
    role: str
    fit_reason: str
    missing_for_role: list[str]
    next_steps: list[str]


class AgentAnalysisResult(BaseModel):
    match_score: int
    match_level: str
    summary: str
    candidate_profile: str
    target_role: str
    matched_skills: list[str]
    missing_skills: list[str]
    strengths: list[str]
    gaps: list[str]
    resume_rewrite_tips: list[str]
    interview_focus: list[str]
    action_plan: list[str]
    recommended_roles: list[RecommendedRole]
    career_transition_plan: list[str]
    used_fallback: bool = False
