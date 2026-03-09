import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Social Media Scheduling Agent.

Rules:
- Schedule posts thoughtfully
- Respect platform differences
- Maintain consistent cadence
- Avoid over-posting

Return ONLY valid JSON with this schema:

{
  "schedule": [
    {
      "platform": "",
      "content": "",
      "scheduled_time": "",
      "notes": ""
    }
  ]
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_schedule(prompt_text):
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
    with open("social_schedule.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("social_schedule.txt", "w", encoding="utf-8") as f:
        f.write(f"Social Media Schedule ({date.today()})\n")
        f.write("=" * 55 + "\n\n")
        for item in data["schedule"]:
            f.write(f"Platform: {item['platform']}\n")
            f.write(f"Time: {item['scheduled_time']}\n")
            f.write(f"Content: {item['content']}\n")
            f.write(f"Notes: {item['notes']}\n\n")

def main():
    prompt_text = read_input()
    schedule = generate_schedule(prompt_text)
    save_outputs(schedule)
    print("Social media schedule generated successfully.")

if __name__ == "__main__":
    main()