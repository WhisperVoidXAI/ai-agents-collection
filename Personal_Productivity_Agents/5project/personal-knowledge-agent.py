import json
import numpy as np
from openai import OpenAI
from datetime import date

# إنشاء العميل (يتطلب OPENAI_API_KEY)
client = OpenAI()

# نموذج الـ Embedding المستخدم لتحويل النص إلى متجهات رقمية
EMBED_MODEL = "text-embedding-3-small"

# نموذج المحادثة المستخدم لتوليد الإجابة
CHAT_MODEL = "gpt-4.1-mini"


# قراءة الملاحظات من ملف notes.txt
def read_notes(path="notes.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f.readlines() if line.strip()]


# إنشاء Embeddings لكل نص (تحويله إلى تمثيل رقمي)
def embed_texts(texts):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=texts
    )
    return [e.embedding for e in response.data]


# حساب التشابه بين متجهين باستخدام Cosine Similarity
def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# تخزين النصوص والـ Embeddings داخل ملف knowledge.json
def store_knowledge(chunks, embeddings):
    records = []
    for text, emb in zip(chunks, embeddings):
        records.append({
            "text": text,
            "embedding": emb,
            "created": date.today().isoformat()
        })

    with open("knowledge.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)

    return records


# تحميل المعرفة المخزنة من الملف
def load_knowledge():
    with open("knowledge.json", "r", encoding="utf-8") as f:
        return json.load(f)


# استرجاع أكثر الملاحظات صلة بالسؤال (بحث دلالي)
def retrieve(query, records, top_k=3):
    query_emb = embed_texts([query])[0]

    scored = []
    for r in records:
        score = cosine_similarity(query_emb, r["embedding"])
        scored.append((score, r["text"]))

    scored.sort(reverse=True)

    return [text for _, text in scored[:top_k]]


# توليد إجابة باستخدام الملاحظات المسترجعة فقط
def answer_query(query, contexts):
    prompt = f"""
Answer the following question using ONLY the provided notes.

Notes:
{chr(10).join(contexts)}

Question:
{query}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    return response.choices[0].message.content


# البرنامج الرئيسي
def main():
    print("Ingesting notes...")

    # 1. قراءة الملاحظات
    chunks = read_notes()

    # 2. إنشاء embeddings
    embeddings = embed_texts(chunks)

    # 3. تخزين المعرفة
    records = store_knowledge(chunks, embeddings)

    print("Knowledge base ready.")

    # 4. طرح سؤال من المستخدم
    query = input("\nAsk a question: ")

    # 5. استرجاع أفضل سياقات مرتبطة بالسؤال
    top_contexts = retrieve(query, records)

    # 6. توليد الإجابة
    answer = answer_query(query, top_contexts)

    print("\nAnswer:")
    print(answer)


if __name__ == "__main__":
    main()