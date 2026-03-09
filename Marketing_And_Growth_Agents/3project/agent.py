import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # requires OPENAI_API_KEY

SYSTEM_PROMPT = """
You are an A/B Test Suggestion Agent.

Rules:
- Propose hypothesis-driven tests
- Avoid overlapping experiments
- Estimate impact qualitatively
- Do NOT guarantee outcomes

Return ONLY valid JSON with this schema:

{
  "tests": [
    {
      "hypothesis": "",
      "element": "",
      "expected_outcome": "",
      "success_metric": "",
      "priority": ""
    }
  ]
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def suggest_tests(prompt_text):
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
    with open("ab_test_suggestions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("ab_test_suggestions.txt", "w", encoding="utf-8") as f:
        f.write(f"A/B Test Suggestions ({date.today()})\n")
        f.write("=" * 55 + "\n\n")
        for i, test in enumerate(data["tests"], start=1):
            f.write(f"Test {i}:\n")
            f.write(f"Hypothesis: {test['hypothesis']}\n")
            f.write(f"Element: {test['element']}\n")
            f.write(f"Expected Outcome: {test['expected_outcome']}\n")
            f.write(f"Success Metric: {test['success_metric']}\n")
            f.write(f"Priority: {test['priority']}\n\n")

def main():
    prompt_text = read_input()
    tests = suggest_tests(prompt_text)
    save_outputs(tests)
    print("A/B test suggestions generated successfully.")

if __name__ == "__main__":
    main()