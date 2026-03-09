import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Product Launch Checklist Agent.

Rules:
- Generate actionable launch checklists
- Cover pre-launch, launch-day, and post-launch
- Avoid unnecessary tasks
- Support cross-functional coordination

Return ONLY valid JSON with this schema:

{
  "pre_launch": [],
  "launch_day": [],
  "post_launch": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_checklist(prompt_text):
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
    with open("launch_checklist.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("launch_checklist.txt", "w", encoding="utf-8") as f:
        f.write(f"Product Launch Checklist ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Pre-Launch:\n")
        for item in data["pre_launch"]:
            f.write(f"- {item}\n")

        f.write("\nLaunch Day:\n")
        for item in data["launch_day"]:
            f.write(f"- {item}\n")

        f.write("\nPost-Launch:\n")
        for item in data["post_launch"]:
            f.write(f"- {item}\n")

def main():
    prompt_text = read_input()
    checklist = generate_checklist(prompt_text)
    save_outputs(checklist)
    print("Product launch checklist generated successfully.")

if __name__ == "__main__":
    main()