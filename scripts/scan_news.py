import json, os, re, sys
from datetime import datetime
from google import genai
from google.genai import types

api_key = os.environ.get("GEMINI_API_KEY", "").strip()
if not api_key:
    print("LOI: Khong tim thay secret GEMINI_API_KEY trong GitHub Actions!")
    sys.exit(1)

client = genai.Client(api_key=api_key)

ACTRESSES = [
    "Go Youn Jung (고윤정)",
    "Go Min Si (고민시)",
    "Lim Ji Yeon (임지연)",
    "Shin Hae Sun (신혜선)",
    "Lee Do-hyun (이도현)",
    "Kim Seon-ho (김선호)",
]

today = datetime.now().strftime("%d/%m/%Y")
prompt = f"""Hôm nay là {today}.
Tìm tin tức MỚI NHẤT trong 24 giờ qua (Soompi, Naver, AsianWiki, Netflix Tudum, What's on Netflix, báo Việt Nam) về phim sắp ra mắt, dự kiến mời (in talks), đang quay hoặc lịch chiếu của:
{chr(10).join(f"- {a}" for a in ACTRESSES)}

Chỉ trả về JSON hợp lệ theo cấu trúc:
{{"updated_at": "{datetime.now().strftime('%Y-%m-%d')}", "news": [{{"actress": "...", "title": "...", "viTitle": "...", "roleType": "main|support|cameo", "status": "...", "schedule": "...", "netflix": "yes|no|tbd", "note": "..."}}]}}"""

response = None
last_error = None

for model_name in ["gemini-3.8-flash", "gemini-3.5-flash-lite"]:
    for use_search in [True, False]:
        try:
            cfg = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())] if use_search else None
            )
            print(f"Thu model={model_name}, search={use_search}...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=cfg,
            )
            print(f"THANH CONG voi {model_name} (search={use_search})")
            break
        except Exception as e:
            last_error = e
            print(f"Loi {model_name} (search={use_search}): {e}")
    if response is not None:
        break

if response is None:
    print(f"THAT BAI TAT CA MODEL. Loi cuoi: {last_error}")
    sys.exit(1)

text = response.text or ""
match = re.search(r"\{.*\}", text, re.S)
if match:
    try:
        data = json.loads(match.group(0))
    except Exception:
        data = {"updated_at": datetime.now().strftime("%Y-%m-%d"), "news": [], "raw": text[:1000]}
else:
    data = {"updated_at": datetime.now().strftime("%Y-%m-%d"), "news": [], "raw": text[:1000]}

with open("daily_news.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Da cap nhat daily_news.json!")
