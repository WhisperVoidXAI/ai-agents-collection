import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Policy Document Summarizer Agent.

Rules:
- Summarize policies clearly and neutrally
- Preserve legal and regulatory intent
- Avoid advice or interpretation
- Highlight scope and obligations

Return ONLY valid JSON with this schema:

{
  "overview": "",
  "scope": "",
  "key_requirements": [],
  "implications": [],
  "limitations_or_ambiguities": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def summarize_policy(prompt_text):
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
    with open("policy_summary.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("policy_summary.txt", "w", encoding="utf-8") as f:
        f.write(f"Policy Summary ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Overview:\n")
        f.write(data["overview"] + "\n\n")

        f.write("Scope:\n")
        f.write(data["scope"] + "\n\n")

        f.write("Key Requirements:\n")
        for r in data["key_requirements"]:
            f.write(f"- {r}\n")

        if data["implications"]:
            f.write("\nImplications:\n")
            for i in data["implications"]:
                f.write(f"- {i}\n")

        if data["limitations_or_ambiguities"]:
            f.write("\nLimitations / Ambiguities:\n")
            for l in data["limitations_or_ambiguities"]:
                f.write(f"- {l}\n")

def main():
    prompt_text = read_input()
    summary = summarize_policy(prompt_text)
    save_outputs(summary)
    print("Policy document summary generated successfully.")

if __name__ == "__main__":
    main()