import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Market Trend Summarization Agent.

Rules:
- Identify meaningful market trends
- Distinguish trends from isolated events
- Avoid speculation and hype
- Highlight implications and uncertainty

Return ONLY valid JSON with this schema:

{
  "overview": "",
  "trends": [
    {
      "trend": "",
      "description": "",
      "implications": ""
    }
  ],
  "risks_and_uncertainties": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def summarize_trends(prompt_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_text}
        ],
        temperature=0.35
    )
    return json.loads(response.choices[0].message.content)

def save_outputs(data):
    with open("market_trends.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("market_trends.txt", "w", encoding="utf-8") as f:
        f.write(f"Market Trend Summary ({date.today()})\n")
        f.write("=" * 50 + "\n\n")

        f.write("Overview:\n")
        f.write(data["overview"] + "\n\n")

        f.write("Key Trends:\n")
        for t in data["trends"]:
            f.write(f"- {t['trend']}\n")
            f.write(f"  {t['description']}\n")
            f.write(f"  Implications: {t['implications']}\n\n")

        f.write("Risks & Uncertainties:\n")
        for r in data["risks_and_uncertainties"]:
            f.write(f"- {r}\n")

def main():
    prompt_text = read_input()
    trends = summarize_trends(prompt_text)
    save_outputs(trends)
    print("Market trend summarization completed successfully.")

if __name__ == "__main__":
    main()