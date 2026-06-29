from openai import OpenAI
from config import QWEN_API_KEY, QWEN_BASE_URL, QWEN_TEXT_MODEL, QWEN_VIDEO_MODEL
import json
import base64
from pathlib import Path

client = OpenAI(
    api_key=QWEN_API_KEY,
    base_url=QWEN_BASE_URL,
)

def ask_qwen_text(prompt: str, temperature: float = 0.3) -> str:
    response = client.chat.completions.create(
        model=QWEN_TEXT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个严谨的 DAPLE C1 葡萄牙语考试备考 AI 系统。"
                    "你必须围绕 DAPLE C1、教材、真题样卷、阅读、写作、听力、口语进行考试导向分析。"
                    "回答要具体、结构化、可执行。"
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content


def ask_qwen_text_json(prompt: str, temperature: float = 0.2) -> dict:
    response_text = ask_qwen_text(
        prompt + "\n\n请只输出合法 JSON，不要输出 Markdown，不要输出解释文字。",
        temperature=temperature,
    )

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(response_text[start:end])
        raise ValueError(f"AI 没有返回合法 JSON：{response_text}")


def ask_qwen(prompt: str, temperature: float = 0.3) -> str:
    return ask_qwen_text(prompt, temperature)


def ask_qwen_json(prompt: str, temperature: float = 0.2) -> dict:
    return ask_qwen_text_json(prompt, temperature)


def _encode_file_to_base64(file_path: str) -> str:
    path = Path(file_path)
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def _guess_mime_type(file_path: str) -> str:
    suffix = Path(file_path).suffix.lower()

    if suffix in [".jpg", ".jpeg"]:
        return "image/jpeg"
    if suffix == ".png":
        return "image/png"
    if suffix == ".webp":
        return "image/webp"
    if suffix == ".mp4":
        return "video/mp4"
    if suffix == ".mov":
        return "video/quicktime"
    if suffix == ".avi":
        return "video/x-msvideo"

    return "application/octet-stream"


def ask_qwen_image(image_path: str, prompt: str, temperature: float = 0.2) -> str:
    mime_type = _guess_mime_type(image_path)
    base64_data = _encode_file_to_base64(image_path)

    response = client.chat.completions.create(
        model=QWEN_VIDEO_MODEL,
        messages=[
            {
                "role": "system",
                "content": "你是 DAPLE C1 葡萄牙语考试材料视觉分析助手。请准确识别图片内容，并进行考试导向分析。",
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{base64_data}"
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            },
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content


def ask_qwen_video(video_url: str, prompt: str, temperature: float = 0.2) -> str:
    response = client.chat.completions.create(
        model=QWEN_VIDEO_MODEL,
        messages=[
            {
                "role": "system",
                "content": "你是 DAPLE C1 葡萄牙语考试视频材料分析助手。请根据视频内容进行结构化分析。",
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "video_url",
                        "video_url": {
                            "url": video_url
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            },
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content
