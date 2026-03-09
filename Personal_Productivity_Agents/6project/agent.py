import json
from datetime import date
from openai import OpenAI

# إنشاء العميل (يتطلب وجود OPENAI_API_KEY في البيئة)
client = OpenAI()

# رسالة النظام: تحدد سلوك وكيل المراجعة بشكل صارم
SYSTEM_PROMPT = """
You are a Daily Goal Reflection Agent.

Your task:
- Compare planned goals with actual outcomes
- Identify what was completed and what was missed
- Analyze reasons for misses
- Extract insights and lessons
- Provide 2–3 actionable suggestions for tomorrow

Return ONLY valid JSON with this schema:

{
  "summary": "",
  "completed_goals": [],
  "missed_goals": [],
  "insights": [],
  "lessons_learned": [],
  "tomorrow_suggestions": []
}
"""

# قراءة محتوى اليوم من ملف day.txt
def read_day(path="day.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# إرسال البيانات إلى النموذج لتوليد تحليل منظم
def reflect(day_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": day_text}
        ],
        temperature=0.3
    )

    # تحويل JSON النصي إلى Dictionary في بايثون
    return json.loads(response.choices[0].message.content)

# حفظ النتائج في ملفين
def save_outputs(data):

    # 1. ملف JSON منظم
    with open("reflection.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    # 2. ملف TXT منسق للقراءة اليومية
    with open("reflection.txt", "w", encoding="utf-8") as f:
        f.write(f"Daily Reflection ({date.today()})\n")
        f.write("=" * 45 + "\n\n")

        f.write("SUMMARY:\n")
        f.write(data["summary"] + "\n\n")

        f.write("COMPLETED GOALS:\n")
        for g in data["completed_goals"]:
            f.write(f"- {g}\n")

        f.write("\nMISSED GOALS:\n")
        for g in data["missed_goals"]:
            f.write(f"- {g}\n")

        f.write("\nINSIGHTS:\n")
        for i in data["insights"]:
            f.write(f"- {i}\n")

        f.write("\nLESSONS LEARNED:\n")
        for l in data["lessons_learned"]:
            f.write(f"- {l}\n")

        f.write("\nSUGGESTIONS FOR TOMORROW:\n")
        for s in data["tomorrow_suggestions"]:
            f.write(f"- {s}\n")

# نقطة تشغيل البرنامج
def main():
    day_text = read_day()

    # توليد المراجعة التحليلية
    reflection = reflect(day_text)

    # حفظ النتائج
    save_outputs(reflection)

    print("Daily reflection generated successfully.")
    print(reflection)

if __name__ == "__main__":
    main()