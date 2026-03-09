import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a SWOT Analysis Agent.

Rules:
- Clearly separate internal and external factors
- Be specific and evidence-based
- Avoid vague or generic statements
- Focus on strategic relevance

Return ONLY valid JSON with this schema:

{
  "strengths": [],
  "weaknesses": [],
  "opportunities": [],
  "threats": [],
  "strategic_observations": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_swot(prompt_text):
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
    with open("swot_analysis.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("swot_analysis.txt", "w", encoding="utf-8") as f:
        f.write(f"SWOT Analysis ({date.today()})\n")
        f.write("=" * 50 + "\n\n")

        f.write("Strengths:\n")
        for s in data["strengths"]:
            f.write(f"- {s}\n")

        f.write("\nWeaknesses:\n")
        for w in data["weaknesses"]:
            f.write(f"- {w}\n")

        f.write("\nOpportunities:\n")
        for o in data["opportunities"]:
            f.write(f"- {o}\n")

        f.write("\nThreats:\n")
        for t in data["threats"]:
            f.write(f"- {t}\n")

        if data["strategic_observations"]:
            f.write("\nStrategic Observations:\n")
            for so in data["strategic_observations"]:
                f.write(f"- {so}\n")

def main():
    prompt_text = read_input()
    swot = generate_swot(prompt_text)
    save_outputs(swot)
    print("SWOT analysis generated successfully.")

if __name__ == "__main__":
    main()