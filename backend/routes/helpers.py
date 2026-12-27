from fastapi import APIRouter, Query
from pydantic import BaseModel
from backend.services.caption_helper import suggest_hashtags, adapt_content, ai_enhance, PLATFORM_LIMITS

router = APIRouter(prefix="/api/helpers", tags=["helpers"])


@router.get("/hashtags")
async def get_hashtags(text: str = Query(..., max_length=5000), count: int = Query(5, ge=1, le=30)):
    return {"hashtags": suggest_hashtags(text, count)}


@router.get("/adapt")
async def get_adapted(text: str = Query(..., max_length=65000), platform: str = Query(...)):
    return {"adapted": adapt_content(text, platform), "limit": PLATFORM_LIMITS.get(platform, 5000)}


class AIEnhanceRequest(BaseModel):
    text: str
    platform: str
    ollama_url: str = "http://localhost:11434"


@router.post("/ai-enhance")
async def ai_enhance_endpoint(body: AIEnhanceRequest):
    result = await ai_enhance(body.text, body.platform, body.ollama_url)
    return {"enhanced": result}
