import json
from openai import OpenAI
from datetime import date
 
client = OpenAI()  # requires OPENAI_API_KEY
 
SYSTEM_PROMPT = """
You are an FAQ Generation Agent.
 
Rules:
- Generate clear, relevant FAQs
- Focus on real user concerns
- Avoid marketing language
- Keep answers concise and honest
 
Return ONLY valid JSON with this schema:
 
{
  "faqs": [
    {
      "question": "",
      "answer": ""
    }
  ]
}
"""
 
def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()
 
def generate_faqs(prompt_text):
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
    with open("faq.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
 
    with open("faq.txt", "w", encoding="utf-8") as f:
        f.write(f"Frequently Asked Questions ({date.today()})\n")
        f.write("=" * 50 + "\n\n")
        for faq in data["faqs"]:
            f.write(f"Q: {faq['question']}\n")
            f.write(f"A: {faq['answer']}\n\n")
 
def main():
    prompt_text = read_input()
    faqs = generate_faqs(prompt_text)
    save_outputs(faqs)
    print("FAQ generation complete.")
 
if __name__ == "__main__":
    main()