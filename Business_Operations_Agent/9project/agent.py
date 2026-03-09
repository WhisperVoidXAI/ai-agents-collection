import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an Internal SOP Generator Agent.

Rules:
- Generate clear, step-by-step SOPs
- Do NOT invent processes
- Use neutral instructional language
- Include roles, scope, and checks

Return ONLY valid JSON with this schema:

{
  "title": "",
  "purpose": "",
  "scope": "",
  "roles_and_responsibilities": [],
  "procedure_steps": [],
  "review_notes": ""
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_sop(prompt_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_text}
        ],
        temperature=0.25
    )
    return json.loads(response.choices[0].message.content)

def save_outputs(data):
    with open("sop.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("sop.txt", "w", encoding="utf-8") as f:
        f.write(f"SOP Document ({date.today()})\n")
        f.write("=" * 55 + "\n\n")
        f.write(f"Title: {data['title']}\n\n")
        f.write(f"Purpose:\n{data['purpose']}\n\n")
        f.write(f"Scope:\n{data['scope']}\n\n")
        f.write("Roles & Responsibilities:\n")
        for r in data["roles_and_responsibilities"]:
            f.write(f"- {r}\n")
        f.write("\nProcedure Steps:\n")
        for i, step in enumerate(data["procedure_steps"], start=1):
            f.write(f"{i}. {step}\n")
        f.write(f"\nReview Notes:\n{data['review_notes']}\n")

def main():
    prompt_text = read_input()
    sop = generate_sop(prompt_text)
    save_outputs(sop)
    print("Internal SOP generated successfully.")

if __name__ == "__main__":
    main()