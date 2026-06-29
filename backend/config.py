import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

load_dotenv(PROJECT_ROOT / ".env")

QWEN_API_KEY = os.getenv("QWEN_API_KEY")

QWEN_BASE_URL = os.getenv(
    "QWEN_BASE_URL",
    "https://dashscope.aliyuncs.com/compatible-mode/v1"
)

QWEN_TEXT_MODEL = os.getenv("QWEN_TEXT_MODEL", "qwen-plus")
QWEN_VIDEO_MODEL = os.getenv("QWEN_VIDEO_MODEL", "qwen-vl-plus")

QWEN_MODEL = os.getenv("QWEN_MODEL", QWEN_TEXT_MODEL)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./data/daple.db"
)

UPLOAD_DIR = BASE_DIR / "data" / "uploads"
EXTRACTED_DIR = BASE_DIR / "data" / "extracted"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

if not QWEN_API_KEY or QWEN_API_KEY.startswith("请填写"):
    print("WARNING: QWEN_API_KEY 尚未正确配置，请在项目根目录 .env 中填写 DashScope API Key。")
