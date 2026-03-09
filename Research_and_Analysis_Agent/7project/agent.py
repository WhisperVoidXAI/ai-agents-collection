import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Survey Insight Extraction Agent.

Rules:
- Identify themes and sentiment from survey responses
- Preserve nuance and representative voice
- Avoid bias or interpretation
- Highlight both majority and minority signals

Return ONLY valid JSON with this schema:

{
  "summary": "",
  "themes": [
    {
      "theme": "",
      "sentiment": "",
      "examples": []
    }
  ],
  "outliers": [],
  "suggested_follow_ups": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def extract_insights(prompt_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_text}
        ],
        temperature=0.3
    )
    return json.loads(response.choices[0].message.content)

def save_outputs(data):
    with open("survey_insights.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("survey_insights.txt", "w", encoding="utf-8") as f:
        f.write(f"Survey Insights ({date.today()})\n")
        f.write("=" * 50 + "\n\n")

        f.write("Summary:\n")
        f.write(data["summary"] + "\n\n")

        for t in data["themes"]:
            f.write(f"Theme: {t['theme']}\n")
            f.write(f"Sentiment: {t['sentiment']}\n")
            f.write("Examples:\n")
            for e in t["examples"]:
                f.write(f"- {e}\n")
            f.write("\n")

        if data["outliers"]:
            f.write("Outliers:\n")
            for o in data["outliers"]:
                f.write(f"- {o}\n")
            f.write("\n")

        if data["suggested_follow_ups"]:
            f.write("Suggested Follow-Up Questions:\n")
            for q in data["suggested_follow_ups"]:
                f.write(f"- {q}\n")

def main():
    prompt_text = read_input()
    insights = extract_insights(prompt_text)
    save_outputs(insights)
    print("Survey insight extraction completed successfully.")

if __name__ == "__main__":
    main()