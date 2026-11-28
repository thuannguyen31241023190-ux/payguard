import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


MODEL = "openai/gpt-oss-20b"


def main() -> None:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "replace_with_your_own_key":
        raise SystemExit("Chưa cấu hình GROQ_API_KEY trong .env")

    print("Đang gọi Groq API...", flush=True)
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": "Đây là phép thử kết nối cho PayGuard. Hãy trả lời ngắn gọn bằng tiếng Việt.",
            }
        ],
    )

    answer = response.choices[0].message.content
    if not answer:
        raise RuntimeError("API trả về nhưng không có nội dung văn bản")

    print("Model:", MODEL)
    print("Phản hồi:", answer.strip())
    print("Token sử dụng:", response.usage)


if __name__ == "__main__":
    main()
