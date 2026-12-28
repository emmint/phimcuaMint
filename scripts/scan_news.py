import json, os, re
from datetime import datetime
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

ACTRESSES = [
    "Go Youn Jung (고윤정)",
    "Go Min Si (고민시)",
    "Lim Ji Yeon (임지연)",
    "Shin Hae Sun (신혜선)",
]

prompt = f"""Hôm nay là {datetime.now().strftime('%d/%m/%Y')}.
Tìm tin tức MỚI NHẤT trong 24 giờ qua (Soompi, Naver, AsianWiki, Netflix Tudum, What's on Netflix, báo Việt Nam) về phim sắp ra mắt, dự kiến mời (in talks), đang quay hoặc lịch chiếu của:
{chr(10).join(f"- {a}" for a in ACTRESSES)}

Trả về JSON duy nhất với cấu trúc:
{{"updated_at": "YYYY-MM-DD", "news": [{{"actress": "...", "title": "...", "viTitle": "...", "roleType": "main|support|cameo", "status": "...", "schedule": "...", "netflix": "yes|no|tbd", "note": "..."}}]}}"""

response = client.models.generate_content(
    model="gemini-2.5-pro",
    contents=prompt,
    config=types.GenerateContentConfig(
        tools=[types.Tool(google_search=types.GoogleSearch())],
    ),
)

text = response.text or ""
match = re.search(r"\{.*\}", text, re.S)
data = json.loads(match.group(0)) if match else {"updated_at": str(datetime.now().date()), "news": []}

with open("daily_news.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("Đã cập nhật daily_news.json")
