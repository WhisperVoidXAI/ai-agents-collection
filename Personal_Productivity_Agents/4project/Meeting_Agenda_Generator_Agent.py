import json
from datetime import date
from openai import OpenAI

# إنشاء العميل (يتطلب وجود OPENAI_API_KEY في البيئة)
client = OpenAI()

# رسالة النظام: تحدد مهمة الوكيل بشكل صارم
SYSTEM_PROMPT = """
You are a Meeting Agenda Generator Agent.

Your job is to generate a clear, time-boxed meeting agenda.

Rules:
- Agenda must fit within the provided duration
- Focus on the meeting objective
- Include time allocation for each item
- Identify decision points where applicable
- Return ONLY valid JSON with this schema:

{
  "meeting_title": "",
  "objective": "",
  "total_duration_minutes": 0,
  "agenda": [
    {
      "topic": "",
      "time_minutes": 0,
      "owner": "",
      "outcome": ""
    }
  ]
}
"""

# قراءة تفاصيل الاجتماع من ملف meeting.txt
def read_input(path="meeting.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# إرسال المدخلات إلى النموذج لتوليد جدول أعمال
def generate_agenda(meeting_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": meeting_text}
        ],
        temperature=0.3
    )

    # تحويل النص الناتج (JSON) إلى Python Dictionary
    return json.loads(response.choices[0].message.content)

# حفظ المخرجات في ملفين: JSON و TXT
def save_outputs(data):

    # 1. ملف JSON منظم للأتمتة
    with open("agenda.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    # 2. ملف TXT جاهز للاستخدام في الاجتماع
    with open("agenda.txt", "w", encoding="utf-8") as f:
        f.write(f"Meeting Agenda ({date.today()})\n")
        f.write("=" * 45 + "\n\n")

        f.write(f"Title: {data['meeting_title']}\n")
        f.write(f"Objective: {data['objective']}\n")
        f.write(f"Duration: {data['total_duration_minutes']} minutes\n\n")

        # كتابة عناصر جدول الأعمال بشكل مرتب
        for i, item in enumerate(data["agenda"], 1):
            f.write(f"{i}. {item['topic']} ({item['time_minutes']} min)\n")
            f.write(f"   Owner: {item['owner']}\n")
            f.write(f"   Outcome: {item['outcome']}\n\n")

# البرنامج الرئيسي
def main():
    meeting_text = read_input()
    agenda = generate_agenda(meeting_text)
    save_outputs(agenda)

    print("Meeting agenda generated successfully.")
    print(agenda)

if __name__ == "__main__":
    main()