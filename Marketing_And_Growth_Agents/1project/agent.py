import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an Ad Copy Generator Agent.

Rules:
- Focus on benefits, not just features
- Match copy to platform and audience
- Provide multiple variations
- Include clear calls-to-action

Return ONLY valid JSON with this schema:

{
  "headlines": [],
  "primary_copy": [],
  "calls_to_action": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_ad_copy(prompt_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_text}
        ],
        temperature=0.5
    )
    return json.loads(response.choices[0].message.content)

def save_outputs(data):
    with open("ad_copy.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("ad_copy.txt", "w", encoding="utf-8") as f:
        f.write(f"Ad Copy Variations ({date.today()})\n")
        f.write("=" * 50 + "\n\n")
        f.write("Headlines:\n")
        for h in data["headlines"]:
            f.write(f"- {h}\n")
        f.write("\nPrimary Copy:\n")
        for p in data["primary_copy"]:
            f.write(f"- {p}\n")
        f.write("\nCalls to Action:\n")
        for c in data["calls_to_action"]:
            f.write(f"- {c}\n")

def main():
    prompt_text = read_input()
    ad_copy = generate_ad_copy(prompt_text)
    save_outputs(ad_copy)
    print("Ad copy generated successfully.")

if __name__ == "__main__":
    main()