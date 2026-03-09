import json
from openai import OpenAI
from datetime import date
 
client = OpenAI()  # requires OPENAI_API_KEY
 
SYSTEM_PROMPT = """
You are a Web Research Agent.
 
Rules:
- Synthesize information from web knowledge
- Focus on relevance and credibility
- Do NOT copy text verbatim
- Clearly separate facts, trends, and uncertainties
 
Return ONLY valid JSON with this schema:
 
{
  "summary": "",
  "key_findings": [],
  "trends": [],
  "open_questions": []
}
"""
 
def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()
 
def conduct_research(prompt_text):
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
    with open("research.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
 
    with open("research.txt", "w", encoding="utf-8") as f:
        f.write(f"Web Research Summary ({date.today()})\n")
        f.write("=" * 50 + "\n\n")
 
        f.write("Summary:\n")
        f.write(data["summary"] + "\n\n")
 
        f.write("Key Findings:\n")
        for k in data["key_findings"]:
            f.write(f"- {k}\n")
 
        f.write("\nTrends:\n")
        for t in data["trends"]:
            f.write(f"- {t}\n")
 
        f.write("\nOpen Questions:\n")
        for q in data["open_questions"]:
            f.write(f"- {q}\n")
 
def main():
    prompt_text = read_input()
    research = conduct_research(prompt_text)
    save_outputs(research)
    print("Web research completed successfully.")
 
if __name__ == "__main__":
    main()