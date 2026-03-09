import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # يتطلب OPENAI_API_KEY

SYSTEM_PROMPT = """
أنت وكيل رؤى لوحة مؤشرات الأداء (KPI Dashboard Insight Agent).

القواعد:
- فسّر مؤشرات الأداء في سياق العمل
- أبرز الاتجاهات والشذوذات
- تجنب إصدار توصيات أو قرارات
- حافظ على نغمة متوازنة

أعد فقط JSON مطابق لهذا المخطط:

{
  "executive_summary": "",
  "key_trends": [],
  "risks": [],
  "opportunities": [],
  "focus_areas": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def generate_insights(prompt_text):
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
    with open("kpi_insights.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("kpi_insights.txt", "w", encoding="utf-8") as f:
        f.write(f"KPI Dashboard Insights ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Executive Summary:\n")
        f.write(data["executive_summary"] + "\n\n")

        f.write("Key Trends:\n")
        for t in data["key_trends"]:
            f.write(f"- {t}\n")

        if data["risks"]:
            f.write("\nRisks:\n")
            for r in data["risks"]:
                f.write(f"- {r}\n")

        if data["opportunities"]:
            f.write("\nOpportunities:\n")
            for o in data["opportunities"]:
                f.write(f"- {o}\n")

        if data["focus_areas"]:
            f.write("\nFocus Areas:\n")
            for f_area in data["focus_areas"]:
                f.write(f"- {f_area}\n")

def main():
    prompt_text = read_input()
    insights = generate_insights(prompt_text)
    save_outputs(insights)
    print("KPI dashboard insights generated successfully.")

if __name__ == "__main__":
    main()