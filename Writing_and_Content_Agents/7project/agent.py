import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an SEO Keyword Expansion Agent.

Rules:
- Expand the seed keyword into relevant SEO terms
- Group keywords by intent and purpose
- Avoid keyword stuffing or spam
- Focus on relevance and clarity

Return ONLY valid JSON with this schema:

{
  "primary_keywords": [],
  "supporting_keywords": [],
  "long_tail_keywords": [],
  "question_keywords": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def expand_keywords(prompt_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_text}
        ],
        temperature=0.4
    )
    return json.loads(response.choices[0].message.content)

def save_outputs(data):
    with open("keywords.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("keywords.txt", "w", encoding="utf-8") as f:
        f.write(f"SEO Keyword Expansion ({date.today()})\n")
        f.write("=" * 45 + "\n\n")

        for section, items in data.items():
            f.write(section.replace("_", " ").title() + ":\n")
            for k in items:
                f.write(f"- {k}\n")
            f.write("\n")

def main():
    prompt_text = read_input()
    keywords = expand_keywords(prompt_text)
    save_outputs(keywords)
    print("SEO keyword expansion complete.")

if __name__ == "__main__":
    main()