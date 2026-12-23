import datetime
import json
import os
import urllib.request
import xml.etree.ElementTree as ET
from google import genai

# 1. Fetch fresh Entertainment & Pop Culture headlines from Google News RSS
RSS_URL = "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-IN&gl=IN&ceid=IN:en"
req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15) as resp:
    xml_data = resp.read()

root = ET.fromstring(xml_data)
headlines = [item.find("title").text for item in root.findall("./channel/item")[:20]]
headline_block = "\n".join(f"- {h}" for h in headlines)

# 2. Convert headlines into 5 Gen-Z voting pairs using Gemini
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

prompt = f"""
You are writing for a fun Gen-Z head-to-head voting game called VIBE CHECK.
Look at these current entertainment/pop-culture headlines:
{headline_block}

Pick the 5 most debatable, lighthearted, viral-worthy topics (movies, gaming, music, memes, internet culture).
STRICT RULE: Completely ignore any deaths, crimes, violence, politics, or tragedies.

Return ONLY valid JSON matching this exact structure (no markdown fences):
{{
  "weekLabel": "This Week's Chaos: {datetime.date.today().strftime('%b %d, %Y')}",
  "updatedAt": "{datetime.date.today().isoformat()}",
  "dilemmas": [
    {{
      "category": "Short 2-word tag",
      "optionA": "Punchy, funny Gen-Z Option A (max 8 words)",
      "optionB": "Punchy, funny Gen-Z Option B (max 8 words)",
      "percentA": 54
    }}
  ]
}}
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

raw = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
data = json.loads(raw)

with open("weekly.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("Updated weekly.json successfully!")
