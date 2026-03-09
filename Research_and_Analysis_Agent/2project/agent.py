import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Competitive Analysis Agent.

Rules:
- Compare competitors objectively
- Identify strengths, weaknesses, and positioning
- Avoid subjective or promotional language
- Focus on strategic insight

Return ONLY valid JSON with this schema:

{
  "overview": "",
  "competitors": [
    {
      "name": "",
      "strengths": [],
      "weaknesses": [],
      "positioning": ""
    }
  ],
  "gaps_and_opportunities": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def analyze_competition(prompt_text):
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
    with open("competitive_analysis.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("competitive_analysis.txt", "w", encoding="utf-8") as f:
        f.write(f"Competitive Analysis ({date.today()})\n")
        f.write("=" * 50 + "\n\n")

        f.write("Overview:\n")
        f.write(data["overview"] + "\n\n")

        for c in data["competitors"]:
            f.write(f"Competitor: {c['name']}\n")

            f.write("Strengths:\n")
            for s in c["strengths"]:
                f.write(f"- {s}\n")

            f.write("Weaknesses:\n")
            for w in c["weaknesses"]:
                f.write(f"- {w}\n")

            f.write(f"Positioning:\n{c['positioning']}\n\n")

        f.write("Gaps and Opportunities:\n")
        for g in data["gaps_and_opportunities"]:
            f.write(f"- {g}\n")

def main():
    prompt_text = read_input()
    analysis = analyze_competition(prompt_text)
    save_outputs(analysis)
    print("Competitive analysis completed successfully.")

if __name__ == "__main__":
    main()