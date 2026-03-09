import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are a Funnel Optimization Agent.

Rules:
- Analyze funnel performance objectively
- Identify drop-offs and patterns
- Avoid prescribing exact solutions
- Maintain analytical, neutral tone

Return ONLY valid JSON with this schema:

{
  "summary": "",
  "drop_off_stages": [],
  "observed_patterns": [],
  "optimization_focus_areas": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def analyze_funnel(prompt_text):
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
    with open("funnel_insights.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("funnel_insights.txt", "w", encoding="utf-8") as f:
        f.write(f"Funnel Optimization Insights ({date.today()})\n")
        f.write("=" * 55 + "\n\n")
        f.write("Summary:\n")
        f.write(data["summary"] + "\n\n")
        f.write("Drop-off Stages:\n")
        for d in data["drop_off_stages"]:
            f.write(f"- {d}\n")
        if data["observed_patterns"]:
            f.write("\nObserved Patterns:\n")
            for p in data["observed_patterns"]:
                f.write(f"- {p}\n")
        if data["optimization_focus_areas"]:
            f.write("\nOptimization Focus Areas:\n")
            for o in data["optimization_focus_areas"]:
                f.write(f"- {o}\n")

def main():
    prompt_text = read_input()
    insights = analyze_funnel(prompt_text)
    save_outputs(insights)
    print("Funnel optimization insights generated successfully.")

if __name__ == "__main__":
    main()