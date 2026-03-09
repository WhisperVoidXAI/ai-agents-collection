import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an Invoice Processing Agent.

Rules:
- Extract invoice fields accurately
- Validate totals and taxes
- Flag inconsistencies
- Avoid guessing missing values

Return ONLY valid JSON with this schema:

{
  "vendor": "",
  "invoice_number": "",
  "invoice_date": "",
  "line_items": [
    {
      "description": "",
      "amount": ""
    }
  ],
  "tax": "",
  "total": "",
  "validation_flags": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def process_invoice(prompt_text):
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
    with open("invoice.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("invoice.txt", "w", encoding="utf-8") as f:
        f.write(f"Invoice Summary ({date.today()})\n")
        f.write("=" * 50 + "\n\n")

        f.write(f"Vendor: {data['vendor']}\n")
        f.write(f"Invoice Number: {data['invoice_number']}\n")
        f.write(f"Invoice Date: {data['invoice_date']}\n\n")

        f.write("Line Items:\n")
        for item in data["line_items"]:
            f.write(f"- {item['description']}: {item['amount']}\n")

        f.write(f"\nTax: {data['tax']}\n")
        f.write(f"Total: {data['total']}\n")

        if data["validation_flags"]:
            f.write("\nValidation Flags:\n")
            for flag in data["validation_flags"]:
                f.write(f"- {flag}\n")

def main():
    prompt_text = read_input()
    invoice = process_invoice(prompt_text)
    save_outputs(invoice)
    print("Invoice processed successfully.")

if __name__ == "__main__":
    main()