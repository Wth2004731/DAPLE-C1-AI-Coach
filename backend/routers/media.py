from fastapi import APIRouter
from schemas import ImageAnalyzeRequest, VideoAnalyzeRequest
from ai_client import ask_qwen_image, ask_qwen_video

router = APIRouter(prefix="/api/media", tags=["media"])

@router.post("/image/analyze")
def analyze_image(req: ImageAnalyzeRequest):
    result = ask_qwen_image(req.image_path, req.prompt)
    return {"result": result}

@router.post("/video/analyze")
def analyze_video(req: VideoAnalyzeRequest):
    result = ask_qwen_video(req.video_url, req.prompt)
    return {"result": result}
