from pydantic import BaseModel
from typing import Optional

class WritingRequest(BaseModel):
    day: Optional[int] = None
    task: str
    user_text: str

class ReadingRequest(BaseModel):
    article: str
    questions: Optional[str] = ""

class SpeakingRequest(BaseModel):
    topic: str
    user_answer: Optional[str] = ""

class ListeningRequest(BaseModel):
    transcript: str

class DailyExplainRequest(BaseModel):
    day: int

class ProgressUpdateRequest(BaseModel):
    day: int
    task_name: str
    completed: bool = True
    time_spent_minutes: int = 0
    reflection: Optional[str] = ""

class ImageAnalyzeRequest(BaseModel):
    image_path: str
    prompt: str

class VideoAnalyzeRequest(BaseModel):
    video_url: str
    prompt: str
