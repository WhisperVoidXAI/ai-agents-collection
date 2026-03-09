import json
from datetime import date
from openai import OpenAI

# إنشاء العميل (يتطلب وجود OPENAI_API_KEY في متغيرات البيئة)
client = OpenAI(api_key="هان بتحط المفتاح ولكني لم اضعه بدو مصاري يا معلم")

# رسالة النظام التي تحدد مهمة الوكيل بوضوح
SYSTEM_PROMPT = """
You are an Email Summarization Agent.

Your job:
1. Summarize the email in 2–3 sentences
2. Extract key points
3. Extract action items (who should do what)
4. Identify deadlines
5. Classify urgency: Low, Medium, or High

Return ONLY valid JSON with this schema:

{
  "summary": "",
  "key_points": [],
  "action_items": [],
  "deadlines": [],
  "urgency": ""
}
"""

# قراءة البريد الإلكتروني من ملف نصي
def read_email(path=r"D:\Desktop\100_Ai_Agents\2project\email.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# إرسال البريد إلى النموذج اللغوي للحصول على تلخيص منظم
def summarize_email(email_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": email_text}
        ],
        temperature=0.2
    )

    # النموذج يعيد JSON كنص → نحوله إلى Dictionary
    return json.loads(response.choices[0].message.content)

# حفظ النتائج في ملفين: JSON + TXT
def save_outputs(data):

    # 1. ملف JSON (مناسب للأتمتة والبرامج الأخرى)
    with open("summary.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    # 2. ملف TXT (مناسب للقراءة البشرية)
    with open("summary.txt", "w", encoding="utf-8") as f:
        f.write(f"Email Summary ({date.today()})\n")
        f.write("=" * 40 + "\n\n")

        f.write("SUMMARY:\n")
        f.write(data["summary"] + "\n\n")

        f.write("KEY POINTS:\n")
        for p in data["key_points"]:
            f.write(f"- {p}\n")

        f.write("\nACTION ITEMS:\n")
        for a in data["action_items"]:
            f.write(f"- {a}\n")

        f.write("\nDEADLINES:\n")
        for d in data["deadlines"]:
            f.write(f"- {d}\n")

        f.write(f"\nURGENCY: {data['urgency']}\n")

# البرنامج الرئيسي
def main():
    email_text = read_email()
    result = summarize_email(email_text)
    save_outputs(result)

    print("Email summarized successfully.")
    print(result)

if __name__ == "__main__":
    main()