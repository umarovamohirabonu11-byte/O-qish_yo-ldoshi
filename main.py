import asyncio
import re
from collections import Counter
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from textblob import TextBlob

BOT_TOKEN = "8150424956:AAHqluMFvY3SAkaXYK2XuR-rTw4nveAZRaA"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        "👋 Salom! Men *O‘qish Yo‘ldoshi*man.\n"
        "Menga so‘z yoki matn yuboring:\n"
        "• Agar so‘z yuborsangiz — uning harflar sonini aytaman.\n"
        "• Agar matn yuborsangiz — qisqacha xulosasi, harflar soni va kayfiyatini aytaman.\n\n"
        "Masalan:\n"
        "`Bugun tarixiy kitob o‘qib chiqdim, lekin charchadim.`",
        parse_mode="Markdown"
    )


def count_letters(word: str) -> int:
    """Soʻz ichidagi faqat harflarni sanaydi."""
    letters = re.findall(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳİıƏəÖöÜü]+", word)
    return sum(len(part) for part in letters)


def simple_summary(text: str, max_sentences: int = 2) -> str:
    """Matndan eng muhim 1-2 gapni tanlab qisqacha xulosa yasaydi."""
    text = text.strip()
    if not text:
        return ""

    sentences = re.split(r'(?<=[.!?])\s+', text)
    words_all = re.findall(r'\w+', text.lower())

    if len(words_all) <= 20:
        return sentences[0].strip() if sentences else text

    words = [w for w in words_all if len(w) > 2 and not w.isdigit()]
    if not words:
        return sentences[0].strip() if sentences else text

    freq = Counter(words)
    max_freq = max(freq.values()) if freq else 1
    for w in freq:
        freq[w] = freq[w] / max_freq

    sentence_scores = []
    for sent in sentences:
        sent_words = re.findall(r'\w+', sent.lower())
        score = sum(freq.get(w, 0) for w in sent_words)
        sentence_scores.append((sent, score))

    top_sentences = [s for s, _ in sorted(sentence_scores, key=lambda x: x[1], reverse=True)[:max_sentences]]
    selected = [s for s in sentences if s in top_sentences]
    summary = " ".join(s.strip() for s in selected[:max_sentences])
    return summary


def detect_mood(text: str) -> str:
    """TextBlob orqali kayfiyatni aniqlash."""
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    # So'z asosida qo‘shimcha tekshiruv
    text_lower = text.lower()
    if any(word in text_lower for word in ["charchadim", "yomon", "zerikdim", "tushkun", "salbiy"]):
        return "😞 Salbiy kayfiyat"
    elif any(word in text_lower for word in ["xursand", "baxtli", "quvonchli", "ijobiy", "yaxshi"]):
        return "😊 Ijobiy kayfiyat"
    else:
        if polarity > 0.2:
            return "😊 Ijobiy kayfiyat"
        elif polarity < -0.2:
            return "😞 Salbiy kayfiyat"
        else:
            return "😐 Betaraf kayfiyat"


@dp.message()
async def analyze_text(message: types.Message):
    text = (message.text or "").strip()
    if not text:
        await message.answer("Iltimos, matn yoki so‘z yuboring.")
        return

    # Agar faqat bitta so‘z bo‘lsa
    if len(text.split()) == 1:
        letters_count = count_letters(text)
        await message.answer(
            f"🔤 So‘z: *{text}*\n"
            f"✳️ Harflar soni: *{letters_count}*",
            parse_mode="Markdown"
        )
        return

    # Aks holda matnni tahlil qilamiz
    summary = simple_summary(text, max_sentences=2)
    if not summary:
        summary = "Qisqacha xulosa topilmadi."

    letters_count = count_letters(text)
    total_chars = len(text)
    mood = detect_mood(text)

    result = (
        f"📝 *Qisqacha xulosa:*\n{summary}\n\n"
        f"📊 *Statistika:*\n"
        f"• Harflar soni: {letters_count}\n"
        f"• Umumiy belgilar: {total_chars}\n\n"
        f"💭 *Kayfiyat:* {mood}"
    )

    await message.answer(result, parse_mode="Markdown")


# --- Ishga tushurish ---
async def main():
    print("✅ O‘qish Yo‘ldoshi ishga tushdi!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
