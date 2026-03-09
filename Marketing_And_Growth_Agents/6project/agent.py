import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an Email Marketing Agent.

Rules:
- Focus on one clear goal per email
- Match tone to audience and lifecycle stage
- Provide multiple subject line options
- Include a clear call-to-action

Return ONLY valid JSON with this schema:

{
  "subject_lines": [],
  "email_body": "",
  "call_to_action": ""
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_email(prompt_text):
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
    with open("email_marketing.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("email_marketing.txt", "w", encoding="utf-8") as f:
        f.write(f"Email Marketing Draft ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Subject Line Options:\n")
        for s in data["subject_lines"]:
            f.write(f"- {s}\n")

        f.write("\nEmail Body:\n")
        f.write(data["email_body"] + "\n\n")

        f.write(f"Call to Action:\n{data['call_to_action']}\n")

def main():
    prompt_text = read_input()
    email = generate_email(prompt_text)
    save_outputs(email)
    print("Email marketing content generated successfully.")

if __name__ == "__main__":
    main()