import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an Influencer Outreach Agent.

Rules:
- Personalize messages based on influencer context
- Emphasize mutual value
- Avoid transactional or entitled language
- Invite conversation, not commitment

Return ONLY valid JSON with this schema:

{
  "greeting": "",
  "personalization": "",
  "brand_context": "",
  "collaboration_proposal": "",
  "call_to_action": "",
  "closing": ""
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_outreach(prompt_text):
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
    with open("influencer_outreach.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("influencer_outreach.txt", "w", encoding="utf-8") as f:
        f.write(f"Influencer Outreach Draft ({date.today()})\n")
        f.write("=" * 55 + "\n\n")
        f.write(f"{data['greeting']}\n\n")
        f.write(f"{data['personalization']}\n\n")
        f.write(f"{data['brand_context']}\n\n")
        f.write(f"{data['collaboration_proposal']}\n\n")
        f.write(f"Next Step:\n{data['call_to_action']}\n\n")
        f.write(f"{data['closing']}\n")

def main():
    prompt_text = read_input()
    outreach = generate_outreach(prompt_text)
    save_outputs(outreach)
    print("Influencer outreach message generated successfully.")

if __name__ == "__main__":
    main()