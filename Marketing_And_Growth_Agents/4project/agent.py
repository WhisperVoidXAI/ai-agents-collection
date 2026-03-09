import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Customer Persona Builder Agent.

Rules:
- Build evidence-based personas
- Avoid stereotypes or assumptions
- Clearly separate data from inference
- Maintain neutral, professional tone

Return ONLY valid JSON with this schema:

{
  "persona_name": "",
  "overview": "",
  "demographics_and_role": "",
  "goals": [],
  "pain_points": [],
  "messaging_cues": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def build_persona(prompt_text):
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
    with open("customer_persona.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("customer_persona.txt", "w", encoding="utf-8") as f:
        f.write(f"Customer Persona ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write(f"Persona Name: {data['persona_name']}\n\n")
        f.write(f"Overview:\n{data['overview']}\n\n")
        f.write(f"Demographics & Role:\n{data['demographics_and_role']}\n\n")

        f.write("Goals:\n")
        for g in data["goals"]:
            f.write(f"- {g}\n")

        f.write("\nPain Points:\n")
        for p in data["pain_points"]:
            f.write(f"- {p}\n")

        f.write("\nMessaging Cues:\n")
        for m in data["messaging_cues"]:
            f.write(f"- {m}\n")

def main():
    prompt_text = read_input()
    persona = build_persona(prompt_text)
    save_outputs(persona)
    print("Customer persona generated successfully.")

if __name__ == "__main__":
    main()