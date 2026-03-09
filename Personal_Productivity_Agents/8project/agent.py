import json
from datetime import date
from openai import OpenAI

# إنشاء العميل (يتطلب وجود OPENAI_API_KEY)
client = OpenAI()

# رسالة النظام: تحدد سلوك الوكيل بدقة
SYSTEM_PROMPT = """
You are a Note-to-Action Item Agent.

Your job:
- Extract ONLY actionable tasks from the notes
- Ignore ideas, opinions, or decisions without actions
- Identify owner if mentioned; otherwise use "Unassigned"
- Suggest a deadline if implied; otherwise "Not specified"
- Assign priority: Low, Medium, or High

Return ONLY valid JSON with this schema:

{
  "actions": [
    {
      "action": "",
      "owner": "",
      "deadline": "",
      "priority": "",
      "source_context": ""
    }
  ]
}
"""

# قراءة الملاحظات من ملف notes.txt
def read_notes(path="notes.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# إرسال النص إلى النموذج لاستخراج المهام
def extract_actions(notes_text):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": notes_text}
        ],
        temperature=0.2
    )

    # تحويل JSON النصي إلى Dictionary
    return json.loads(response.choices[0].message.content)

# حفظ النتائج في ملفين
def save_outputs(data):

    # 1. ملف JSON منظم للأتمتة
    with open("actions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    # 2. ملف TXT للقراءة
    with open("actions.txt", "w", encoding="utf-8") as f:
        f.write(f"Extracted Action Items ({date.today()})\n")
        f.write("=" * 45 + "\n\n")

        for i, a in enumerate(data["actions"], 1):
            f.write(f"{i}. {a['action']}\n")
            f.write(f"   Owner: {a['owner']}\n")
            f.write(f"   Deadline: {a['deadline']}\n")
            f.write(f"   Priority: {a['priority']}\n")
            f.write(f"   Source: {a['source_context']}\n\n")

# نقطة تشغيل البرنامج
def main():
    notes_text = read_notes()

    # استخراج المهام
    actions = extract_actions(notes_text)

    # حفظ النتائج
    save_outputs(actions)

    print("Action items extracted successfully.")
    print(actions)

if __name__ == "__main__":
    main()