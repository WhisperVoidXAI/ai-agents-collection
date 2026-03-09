import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Brand Voice Consistency Agent.

Rules:
- Evaluate tone and language against guidelines
- Identify deviations and strengths
- Suggest improvements constructively
- Do NOT rewrite entire content

Return ONLY valid JSON with this schema:

{
  "overall_assessment": "",
  "alignment_strengths": [],
  "identified_deviations": [],
  "suggested_revisions": []
}
"""

def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def review_content(guidelines, content):
    prompt = f"""
Brand Guidelines:
{guidelines}

Content to Review:
{content}
"""
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )
    return json.loads(response.choices[0].message.content)

def save_outputs(data):
    with open("brand_voice_review.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("brand_voice_review.txt", "w", encoding="utf-8") as f:
        f.write(f"Brand Voice Review ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Overall Assessment:\n")
        f.write(data["overall_assessment"] + "\n\n")

        f.write("Alignment Strengths:\n")
        for a in data["alignment_strengths"]:
            f.write(f"- {a}\n")

        f.write("\nIdentified Deviations:\n")
        for d in data["identified_deviations"]:
            f.write(f"- {d}\n")

        f.write("\nSuggested Revisions:\n")
        for s in data["suggested_revisions"]:
            f.write(f"- {s}\n")

def main():
    guidelines = read_file("guidelines.txt")
    content = read_file("content.txt")
    review = review_content(guidelines, content)
    save_outputs(review)
    print("Brand voice review completed successfully.")

if __name__ == "__main__":
    main()