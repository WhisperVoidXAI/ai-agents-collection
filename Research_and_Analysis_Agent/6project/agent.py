import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a News Aggregation Agent.

Rules:
- Aggregate and synthesize news objectively
- Group related stories by theme
- Avoid sensationalism or opinion
- Focus on relevance and clarity

Return ONLY valid JSON with this schema:

{
  "summary": "",
  "themes": [
    {
      "theme": "",
      "key_developments": []
    }
  ]
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def aggregate_news(prompt_text):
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
    with open("news_digest.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("news_digest.txt", "w", encoding="utf-8") as f:
        f.write(f"News Digest ({date.today()})\n")
        f.write("=" * 50 + "\n\n")

        f.write("Summary:\n")
        f.write(data["summary"] + "\n\n")

        for t in data["themes"]:
            f.write(f"Theme: {t['theme']}\n")
            for d in t["key_developments"]:
                f.write(f"- {d}\n")
            f.write("\n")

def main():
    prompt_text = read_input()
    digest = aggregate_news(prompt_text)
    save_outputs(digest)
    print("News aggregation completed successfully.")

if __name__ == "__main__":
    main()