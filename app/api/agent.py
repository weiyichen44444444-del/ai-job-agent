from fastapi import APIRouter

from app.schemas.agent import (
    AgentAnalysisRequest,
    AgentAnalysisResult,
    MatchRequest,
    MatchResult,
    TextMatchRequest,
)
from app.services.agent_service import match_resume_to_job, match_text_resume_to_job
from app.services.llm_agent_service import analyze_resume_with_agent


router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/match", response_model=MatchResult)
def match_job(request: MatchRequest):
    return match_resume_to_job(request.resume, request.job)

@router.post("/match/text", response_model=MatchResult)
def match_text_job(request: TextMatchRequest):
    return match_text_resume_to_job(request)

@router.post("/analyze", response_model=AgentAnalysisResult)
def analyze_job_match(request: AgentAnalysisRequest):
    return analyze_resume_with_agent(request)