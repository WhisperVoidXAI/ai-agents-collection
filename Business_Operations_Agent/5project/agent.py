import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Lead Qualification Agent.

Rules:
- Assess lead fit and intent
- Be transparent and explainable
- Avoid hard predictions
- Flag uncertainty clearly

Return ONLY valid JSON with this schema:

{
  "lead_name": "",
  "qualification_status": "",
  "fit_summary": "",
  "intent_level": "",
  "priority": "",
  "recommended_action": "",
  "confidence": "",
  "flags": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def qualify_lead(prompt_text):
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
    with open("lead_qualification.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("lead_qualification.txt", "w", encoding="utf-8") as f:
        f.write(f"Lead Qualification ({date.today()})\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Lead: {data['lead_name']}\n")
        f.write(f"Status: {data['qualification_status']}\n")
        f.write(f"Priority: {data['priority']}\n")
        f.write(f"Intent Level: {data['intent_level']}\n\n")
        f.write("Fit Summary:\n")
        f.write(data["fit_summary"] + "\n\n")
        f.write(f"Recommended Action:\n{data['recommended_action']}\n")
        f.write(f"\nConfidence: {data['confidence']}\n")
        if data["flags"]:
            f.write("\nFlags:\n")
            for flag in data["flags"]:
                f.write(f"- {flag}\n")

def main():
    prompt_text = read_input()
    qualification = qualify_lead(prompt_text)
    save_outputs(qualification)
    print("Lead qualification completed successfully.")

if __name__ == "__main__":
    main()