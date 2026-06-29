from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routers import materials, analysis, plan, daily, reading, writing, speaking, listening, errors, progress, media, assistant

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DAPLE C1 AI Coach Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(materials.router)
app.include_router(analysis.router)
app.include_router(plan.router)
app.include_router(daily.router)
app.include_router(reading.router)
app.include_router(writing.router)
app.include_router(speaking.router)
app.include_router(listening.router)
app.include_router(errors.router)
app.include_router(progress.router)
app.include_router(media.router)
app.include_router(assistant.router)


@app.get("/")
def root():
    return {
        "message": "DAPLE C1 AI Coach Backend is running",
        "assistant_routes": [
            "/api/assistant/chat",
            "/api/assistant/file"
        ]
    }
