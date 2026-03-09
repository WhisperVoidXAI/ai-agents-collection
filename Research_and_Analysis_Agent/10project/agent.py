import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an Investment Thesis Generator Agent.

Rules:
- Build structured, balanced investment theses
- Clearly separate rationale and assumptions
- Explicitly surface risks
- Avoid hype, predictions, or financial advice

Return ONLY valid JSON with this schema:

{
  "thesis_summary": "",
  "rationale": "",
  "catalysts": [],
  "risks": [],
  "conclusion": ""
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_thesis(prompt_text):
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
    with open("investment_thesis.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("investment_thesis.txt", "w", encoding="utf-8") as f:
        f.write(f"Investment Thesis ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Thesis Summary:\n")
        f.write(data["thesis_summary"] + "\n\n")

        f.write("Rationale:\n")
        f.write(data["rationale"] + "\n\n")

        f.write("Key Catalysts:\n")
        for c in data["catalysts"]:
            f.write(f"- {c}\n")

        f.write("\nRisks:\n")
        for r in data["risks"]:
            f.write(f"- {r}\n")

        f.write("\nConclusion:\n")
        f.write(data["conclusion"] + "\n")

def main():
    prompt_text = read_input()
    thesis = generate_thesis(prompt_text)
    save_outputs(thesis)
    print("Investment thesis generated successfully.")

if __name__ == "__main__":
    main()