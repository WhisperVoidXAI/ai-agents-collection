import json
from openai import OpenAI
from datetime import date

client = OpenAI()  # يتطلب OPENAI_API_KEY

SYSTEM_PROMPT = """
أنت وكيل تحليل أداء الحملات التسويقية.

القواعد:
- فسّر المقاييس بالنسبة للأهداف
- أبرز الاتجاهات، المخاطر، والفرص
- تجنب إصدار توصيات مباشرة
- حافظ على نغمة تحليلية وحيادية

أعد فقط JSON مطابق لهذا المخطط:

{
  "executive_summary": "",
  "key_insights": [],
  "risks": [],
  "optimization_opportunities": []
}
"""

def read_input(path="input.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def analyze_campaign(prompt_text):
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
    with open("campaign_analysis.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    with open("campaign_analysis.txt", "w", encoding="utf-8") as f:
        f.write(f"Campaign Performance Analysis ({date.today()})\n")
        f.write("=" * 55 + "\n\n")

        f.write("Executive Summary:\n")
        f.write(data["executive_summary"] + "\n\n")

        f.write("Key Insights:\n")
        for i in data["key_insights"]:
            f.write(f"- {i}\n")

        if data["risks"]:
            f.write("\nRisks:\n")
            for r in data["risks"]:
                f.write(f"- {r}\n")

        if data["optimization_opportunities"]:
            f.write("\nOptimization Opportunities:\n")
            for o in data["optimization_opportunities"]:
                f.write(f"- {o}\n")

def main():
    prompt_text = read_input()
    analysis = analyze_campaign(prompt_text)
    save_outputs(analysis)
    print("Campaign performance analysis generated successfully.")

if __name__ == "__main__":
    main()