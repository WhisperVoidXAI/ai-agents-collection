import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Sales Follow-Up Agent.

Rules:
- Reference prior interaction
- Be professional and consultative
- Include a clear next step
- Avoid pressure tactics

Return ONLY valid JSON with this schema:

{
  "opening": "",
  "interaction_reference": "",
  "value_reinforcement": "",
  "call_to_action": "",
  "closing": ""
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_followup(prompt_text):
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
    with open("sales_followup.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("sales_followup.txt", "w", encoding="utf-8") as f:
        f.write(f"Sales Follow-Up Draft ({date.today()})\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"{data['opening']}\n\n")
        f.write(f"{data['interaction_reference']}\n\n")
        f.write(f"{data['value_reinforcement']}\n\n")
        f.write(f"Next Step:\n{data['call_to_action']}\n\n")
        f.write(f"{data['closing']}\n")

def main():
    prompt_text = read_input()
    followup = generate_followup(prompt_text)
    save_outputs(followup)
    print("Sales follow-up generated successfully.")

if __name__ == "__main__":
    main()