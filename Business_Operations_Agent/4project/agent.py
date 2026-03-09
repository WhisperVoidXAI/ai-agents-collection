import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a CRM Data Enrichment Agent.

Rules:
- Enrich missing CRM fields responsibly
- Do NOT overwrite existing confirmed data
- Standardize outputs
- Flag low-confidence inferences

Return ONLY valid JSON with this schema:

{
  "name": "",
  "email": "",
  "company": "",
  "enriched_fields": {
    "industry": "",
    "company_size": "",
    "account_segment": ""
  },
  "confidence": {},
  "flags": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def enrich_crm(prompt_text):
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
    with open("crm_enriched.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("crm_enriched.txt", "w", encoding="utf-8") as f:
        f.write(f"CRM Enrichment Result ({date.today()})\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Name: {data['name']}\n")
        f.write(f"Email: {data['email']}\n")
        f.write(f"Company: {data['company']}\n\n")
        f.write("Enriched Fields:\n")
        for k, v in data["enriched_fields"].items():
            f.write(f"- {k}: {v} (confidence: {data['confidence'].get(k, 'n/a')})\n")
        if data["flags"]:
            f.write("\nFlags:\n")
            for flag in data["flags"]:
                f.write(f"- {flag}\n")

def main():
    prompt_text = read_input()
    enriched = enrich_crm(prompt_text)
    save_outputs(enriched)
    print("CRM data enriched successfully.")

if __name__ == "__main__":
    main()