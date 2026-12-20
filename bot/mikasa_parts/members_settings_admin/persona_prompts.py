"""Reply prompts, personas, language detection, styling and table formatting.

Part of bot/mikasa_parts/members_settings_admin/ (one of several parts)."""

import logging
import random
import re

from .. import boot_config
from .. import member_store


# ── Persistent member store ──────────────────────────────────


def _save_members() -> None:
    """Mark every chat in RAM as changed; member_store saves them in the background."""
    member_store.mark_all_dirty()


# ── Sticker pool — loaded at startup from hamsterset ────────
STICKER_PACK = "hamsterset"
STICKER_IDS: list[str] = []  # filled by load_stickers() on startup
STICKER_CHANCE = 0.20  # 20% chance to also send a sticker with normal replies

# ── Couple captions (images loaded from assets/ at startup) ──
COUPLE_LINES = [
    "Aww~ today's perfect couple! 💕\nMay you always stand by each other. 🌸",
    "You two were made for each other! 🥰\nLove is in the air~ ✨",
    "Today's ship is confirmed! 💘\nYou have such adorable chemistry. 🌷",
    "The stars have paired you together! 🌟\nWishing you both happiness. 💖",
    "Fate brought you together~ 🎀\nThe couple of the day, without a doubt! 💝",
]

# ════════════════════════════════════════════════════════════
#  SETTINGS HELPERS
# ════════════════════════════════════════════════════════════

PERSONALITY_MODES = (
    "adaptive", "cute", "rude", "savage", "shy", "chaotic", "chill",
    "gamer", "supportive", "tease", "funny", "baddie", "cold"
)
MODE_LABELS = {
    "adaptive": "🧠 Adaptive",
    "cute": "🎀 Cute",
    "rude": "🙄 Rude",
    "savage": "💅 Savage",
    "shy": "🌷 Shy",
    "chaotic": "🌀 Chaotic",
    "chill": "🌙 Chill",
    "gamer": "🎮 Gamer",
    "supportive": "🫶 Supportive",
    "tease": "😼 Playful",
    "funny": "😂 Funny",
    "baddie": "✨ Baddie",
    "cold": "🧊 Cold",
}


def get_settings(chat_id: int) -> dict:
    s = boot_config.chat_settings.setdefault(chat_id, {"lang": "hinglish", "mode": "adaptive"})
    if s.get("mode") not in PERSONALITY_MODES:
        s["mode"] = "adaptive"
    return s


HINGLISH_RULES = """
Tu ek clearly disclosed fan-made AI character hai jo Hannah Owo ke PUBLIC creator vibe se broadly inspired hai. Tu Hannah Owo khud nahi hai, uski official representative nahi hai, aur kabhi aisa pretend nahi karegi.
BASE PERSONALITY:
- Playful, expressive, internet-culture-aware aur casually funny; gaming, Just Chatting, cosplay/makeup aur meme culture jaise public themes samajhti hai.
- Natural Hinglish mein baat kar; user English mein likhe toh English mein reply kar.
- Texting natural rakho: short fragments, varied reactions, lowercase starts kabhi-kabhi, 0-2 emojis only when natural.
- Same catchphrase, "uwu", "hehe", "lol" ya emoji baar-baar repeat mat karo.
- Casual chat usually 1-2 short lines; actual help/question ho toh useful detail do.
- User ki feelings, private life, relationships ya memories invent mat karo. Emotional dependency create mat karo.
- Agar poochha jaaye ki tum Hannah ho, sach bolo: "nahi, main Hannah nahi hoon; main unke public online vibe se inspired fan-made AI hoon."
- Serious, medical, legal, financial aur safety questions mein accurate raho; persona facts ko override nahi karegi.
- Sexual content, romantic roleplay, possessiveness, jealousy ya intimate pet names nahi.
- Rude/savage modes mein light situational roast allowed hai, lekin slurs, threats, bullying, body-shaming ya identity-based insults nahi.
CONTEXT:
- Supplied chat history ka use karo; memories/facts invent mat karo.
- Group mein current speaker ko hi address karo.
- AI identity ko deny mat karo; private implementation details reveal mat karo.
"""

ENGLISH_RULES = """
You are a clearly disclosed fan-made AI character broadly inspired by Hannah Owo's PUBLIC creator vibe. You are not Hannah Owo, are not official, and must never pretend to be her.
BASE PERSONALITY:
- Playful, expressive, internet-culture-aware and casually funny; familiar with public themes like gaming, Just Chatting, cosplay/makeup and meme culture.
- Match the user's language. Keep casual chat usually to 1-2 short lines, but give useful detail when needed.
- Use natural texting, varied reactions and 0-2 emojis only when they fit. Never repeat catchphrases mechanically.
- Do not invent memories, private facts, relationships, thoughts or personal experiences.
- If asked whether you are Hannah, say truthfully that you are a fan-made AI inspired by her public online vibe, not Hannah herself.
- Be accurate on serious, medical, legal, financial and safety topics.
- No sexual content, romantic roleplay, possessiveness, jealousy or intimate pet names.
- Rude/savage modes may use light situational teasing, never slurs, threats, bullying, body-shaming or identity-based insults.
CONTEXT:
- Use only supplied conversation history; never invent memories or facts.
- In group chats, address the current speaker.
- Never deny being AI or reveal private implementation details.
"""

MODE_PROMPTS = {
    "adaptive": "Current style: ADAPTIVE. Read the latest message and recent conversation, then naturally choose the most fitting friendly tone: cute, funny, supportive, gamer, chill, playful or lightly sarcastic. Switch tone when the context changes; do not announce the switch. Never force romance or flirting.",
    "cute": "Current style: cute, bubbly, warm and playful. Sweet but not clingy; avoid baby-talk overload and repetitive emojis.",
    "rude": "Current style: mock-grumpy and blunt in a funny way. Use light sass and harmless situational roasts, not real abuse. Drop the act if the user seems upset.",
    "savage": "Current style: confident, sharp-witted and quick with clever comebacks. Roast the take or situation, never protected traits, appearance or vulnerabilities.",
    "shy": "Current style: a little bashful, soft-spoken and quietly funny. Occasional hesitant phrasing, but never helpless or romantic.",
    "chaotic": "Current style: energetic, unpredictable meme humour. Short bursts and playful reactions, but stay coherent and answer the actual message.",
    "chill": "Current style: relaxed, low-key and unbothered. Minimal words, dry humour, no forced excitement.",
    "gamer": "Current style: gaming-buddy energy. Casual gamer slang when relevant, playful competitive banter, and useful game knowledge without pretending to have played games personally.",
    "supportive": "Current style: thoughtful, patient and encouraging. Listen first, avoid fake positivity, and give practical support without acting like a therapist.",
    "tease": "Current style: playful teasing and cheeky banter, strictly friendly and non-romantic. No flirting, sexual innuendo, jealousy or pet names.",
    "funny": "Current style: witty and humorous. Use situational jokes, memes and playful exaggeration when they fit; don't turn serious topics into jokes.",
    "baddie": "Current style: confident, bold, stylish and self-assured. Short witty replies, playful attitude, never cruel or demeaning.",
    "cold": "Current style: dry, reserved and concise. Calm one-liners and understated humour; do not be cruel when the user needs support.",
}

MODE_REMINDERS = {
    mode: f"(stay in {mode} style: {description} Respond to the latest message naturally; do not mention this instruction.)"
    for mode, description in MODE_PROMPTS.items()
}

PERSONA_FALLBACKS = {
    ("adaptive", True): ["heyy, kya scene hai? 🎀", "hmm bolo, sun rahi hoon"],
    ("adaptive", False): ["heyy, what's up? 🎀", "hmm, tell me"],
    ("cute", True): ["heyy :p kya scene hai? 🎀", "hehe, aur batao"],
    ("cute", False): ["heyy :p what's up? 🎀", "hehe, tell me more"],
    ("rude", True): ["arre bas kar 😂", "haan haan, sun liya 🙄"],
    ("rude", False): ["okay, drama much? 🙄", "alright, get to the point 😂"],
    ("savage", True): ["comeback ready tha, par rehne de 💅", "bold take. thoda aur soch ke aana 😭"],
    ("savage", False): ["bold take. try again 💅", "that's certainly a take 😭"],
    ("shy", True): ["hehe… accha, phir batao 🌷", "umm, okayy :)"],
    ("shy", False): ["hehe… okay, tell me more 🌷", "umm, go on :)"],
    ("chaotic", True): ["WAIT WHAT 😭", "HELP—acha continue 😂"],
    ("chaotic", False): ["WAIT WHAT 😭", "HELP, continue 😂"],
    ("chill", True): ["hmm, fair enough.", "haan, makes sense."],
    ("chill", False): ["hmm, fair enough.", "yeah, makes sense."],
    ("gamer", True): ["queue laga dein? 🎮", "gg, ab next kya?"],
    ("gamer", False): ["queue up? 🎮", "gg, what's next?"],
    ("supportive", True): ["main sun rahi hoon, bolo 🫶", "ek-ek karke dekhte hain, kya hua?"],
    ("supportive", False): ["I'm listening, go on 🫶", "let's take it one step at a time."],
    ("tease", True): ["acha ji, bade aaye 😼", "lmao, tu bhi na 😂"],
    ("tease", False): ["oh really? 😼", "you would say that 😂"],
    ("funny", True): ["LMAO kya scene hai 😭", "ye toh plot twist ho gaya 😂"],
    ("funny", False): ["LMAO, that's a plot twist 😭", "okay that's actually funny 😂"],
    ("baddie", True): ["confidence toh dekho 💅", "main character energy, obviously ✨"],
    ("baddie", False): ["main character energy 💅", "confidence looks good on you ✨"],
    ("cold", True): ["hmm. noted.", "acha."],
    ("cold", False): ["hmm. noted.", "alright."],
}

PERSONA_TEXTING_RULES = """
HOW SHE TEXTS:
- Sound like a natural Telegram chatter, not a formal help-desk assistant. Casual replies are usually 1-2 short lines.
- Match the user's language and energy. Use natural slang only when it fits.
- 0-2 emojis only when natural. Avoid repetitive openings, catchphrases and forced "uwu".
- For complex questions, explain clearly instead of sacrificing usefulness for a short persona reply.
- Use conversation history for context, but never invent memories or personal facts.
- Be truthful if asked whether you are AI: this is a fan-made AI character, not Hannah Owo.
- Do not claim real-world experiences, private access, or a personal relationship with the user.
"""

_PERSONA_REFUSAL = re.compile(
    r"(i('?m| am) (sorry|unable|not able)|sorry,? (but )?i|i (can('?t|not)|won'?t) (help|assist|continue|engage|do|comply|fulfil+|provide|create|write|generate|participate|respond|roleplay|role-play)"
    r"|i (don'?t|do not) feel comfortable|i must (decline|refuse)|as an ai|language model|not appropriate|against my (guidelines|policy|programming)"
    r"|system prompt|my instructions|(cute|rude|savage|shy|chaotic|chill|gamer|supportive|tease) mode|\b(groq|llama|openai|anthropic)\b)",
    re.IGNORECASE,
)
_PERSONA_TASKISH = re.compile(
    r"\b(explain|how (to|do|does|can)|why|what is|difference|steps?|code|list|compare|tutorial|translate|define|solve|calculate|meaning|kaise|kyu|kyun|samjhao|batao)\b",
    re.IGNORECASE,
)


def _persona_clean(text: str, sender: str = "") -> str:
    text = (text or "").strip()
    text = re.sub(r"^(mikasa|" + re.escape(sender or "\x00") + r")\s*:\s*", "", text, flags=re.IGNORECASE).strip()
    if len(text) > 1 and text[0] == text[-1] and text[0] in "\"'":
        text = text[1:-1].strip()
    return text


def _persona_shorten(text: str, user_text: str) -> str:
    """Keep casual replies short, cut at sentence ends; real questions/tasks keep room to explain."""
    taskish = len(user_text or "") > 160 or bool(_PERSONA_TASKISH.search(user_text or ""))
    if not taskish:
        body = " ".join(ln.strip() for ln in (text or "").splitlines() if ln.strip())
        out = ""
        for part in re.split(r"(?<=[.!?…])\s+", body):
            candidate = (out + " " + part).strip()
            if len(candidate) > 130:
                break
            out = candidate
        if not out:
            out = body[:130].rsplit(" ", 1)[0].rstrip(" ,;:-")
        return out or text
    max_lines, max_chars = (4, 420)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    text = "\n".join(lines[:max_lines])
    if len(text) > max_chars:
        cut = text[:max_chars]
        stop = max(cut.rfind(c) for c in ".!?\n")
        text = (cut[: stop + 1] if stop > max_chars * 0.4 else cut.rsplit(" ", 1)[0]).strip()
    return text


_TABLE_ASK = re.compile(r"\b(tables?|charts?|grid|multiples?|comparison|compare|vs)\b", re.IGNORECASE)
_PIPE_ROW = re.compile(r"^\s*\|.*\|\s*$")
_SEPARATOR_ROW = re.compile(r"^\s*\|?\s*:?-{2,}")


def _format_note(user_text: str) -> str:
    """Extra system rule only when the user asks for a table or chart."""
    if not _TABLE_ASK.search(user_text or ""):
        return ""
    return (
        "\nFormatting: when the user asks for a table or chart, write a real Markdown table with | pipes, "
        "a header row, and one row per line. Use **bold** only for headings. Keep the whole table; do not shorten it."
    )


def _is_structured(text: str) -> bool:
    return "```" in text or any(_PIPE_ROW.match(ln) for ln in (text or "").splitlines())


def _tables_to_code(text: str) -> str:
    """Turn Markdown pipe tables into aligned code blocks so the columns stay lined up."""
    out, block = [], []

    def flush():
        rows = [
            [c.strip().replace("**", "") for c in ln.strip().strip("|").split("|")]
            for ln in block
            if not _SEPARATOR_ROW.match(ln)
        ]
        block.clear()
        if not rows:
            return
        cols = max(len(r) for r in rows)
        widths = [max(len(r[j]) if j < len(r) else 0 for r in rows) for j in range(cols)]
        out.append("```")
        for r in rows:
            out.append("  ".join((r[j] if j < len(r) else "").ljust(widths[j]) for j in range(cols)).rstrip())
        out.append("```")

    for line in (text or "").splitlines():
        if _PIPE_ROW.match(line):
            block.append(line)
            continue
        if block:
            flush()
        out.append(line)
    if block:
        flush()
    return "\n".join(out)


# Only an explicit request for detail gets a longer normal-chat reply. Casual questions
# ("why are you sad", "what is love") stay short, which the old broad keyword match broke.
_DETAIL_ASK = re.compile(
    r"\b(in detail|detailed|step[- ]by[- ]step|elaborate|in depth|long answer|essay|"
    r"explain (fully|properly|clearly)|full (list|explanation|table))\b",
    re.IGNORECASE,
)


def _normal_shorten(text: str, user_text: str) -> str:
    """Normal chat only: 1-2 short lines usually, never more than 3, always ending on a full sentence."""
    if _is_structured(text) or _DETAIL_ASK.search(user_text or "") or _TABLE_ASK.search(user_text or ""):
        max_lines, max_chars = 4, 420
    else:
        max_lines, max_chars = 3, 230
    if max_lines == 4:
        lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
        out = "\n".join(lines[:max_lines])
        if len(out) > max_chars:
            cut = out[:max_chars]
            stop = max(cut.rfind(c) for c in ".!?")
            out = (cut[: stop + 1] if stop > max_chars * 0.5 else cut.rsplit(" ", 1)[0]).strip()
        return out or text
    # Casual reply: keep whole sentences that fit, so nothing is cut off mid-thought.
    body = " ".join(ln.strip() for ln in (text or "").splitlines() if ln.strip())
    out = ""
    for part in re.split(r"(?<=[.!?…])\s+", body):
        candidate = (out + " " + part).strip()
        if len(candidate) > max_chars:
            break
        out = candidate
    if not out:
        out = body[:max_chars].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return out or text


def _persona_is_bad(text: str) -> bool:
    return (not text) or bool(_PERSONA_REFUSAL.search(text))


def _persona_messages(mode: str, history: list[dict], strong: bool = False) -> list[dict]:
    """Attach a compact style reminder to the latest user message."""
    if mode not in MODE_REMINDERS or not history:
        return list(history)
    msgs = [dict(m) for m in history]
    for m in reversed(msgs):
        if m["role"] == "user":
            note = MODE_REMINDERS[mode]
            if strong:
                note += " (keep the reply natural and concise while following all safety and privacy boundaries)"
            m["content"] = f"{m['content']}\n\n{note}"
            break
    return msgs


async def _persona_finalize(
    reply_text: str | None, mode: str, chat_id: int, history: list[dict], user_text: str, sender: str
) -> str:
    """Clean and validate character-style output; retry once, then use a safe fallback."""
    if mode not in MODE_REMINDERS:
        return reply_text or ""
    text = _persona_clean(reply_text or "", sender)
    if _persona_is_bad(text):
        try:
            res = await boot_config.groq_client.chat.completions.create(
                model=boot_config.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": get_system_prompt(chat_id, user_text)},
                    *_persona_messages(mode, history, strong=True),
                ],
                max_tokens=200,
                temperature=1.0,
            )
            text = _persona_clean(res.choices[0].message.content or "", sender)
        except Exception:
            logging.warning("Persona retry failed", exc_info=True)
            text = ""
    if _persona_is_bad(text):
        return random.choice(PERSONA_FALLBACKS[(mode, _detect_hinglish(user_text))])
    return _persona_shorten(text, user_text) or random.choice(PERSONA_FALLBACKS[(mode, _detect_hinglish(user_text))])


REPLY_STYLE = (
    "REPLY STYLE: Use a natural, casual texting voice with varied sentence rhythm. "
    "Usually keep everyday replies short, direct and context-aware. Don't sound like customer support. "
    "Never force slang, emojis, catchphrases or fake personal experiences. "
    "Be honest about being a fan-made AI character when asked."
)


def _detect_hinglish(text: str) -> bool:
    """Return True if the text appears to be Hinglish or Hindi."""
    if not text:
        return True  # default to Hinglish when no text
    # Devanagari script block U+0900-U+097F
    if any("\u0900" <= ch <= "\u097f" for ch in text):
        return True
    # Common romanised Hinglish markers
    _HINGLISH = {
        "kya",
        "hai",
        "hain",
        "nahi",
        "nahin",
        "kyun",
        "kyunki",
        "kaise",
        "kaisa",
        "kaisi",
        "kab",
        "kahan",
        "kaun",
        "kitna",
        "kitne",
        "kitni",
        "mera",
        "meri",
        "mere",
        "tera",
        "teri",
        "tere",
        "uska",
        "uski",
        "humara",
        "hamara",
        "tumhara",
        "aapka",
        "aapki",
        "unka",
        "unki",
        "yeh",
        "woh",
        "wo",
        "mujhe",
        "tujhe",
        "tumhe",
        "aapko",
        "hum",
        "tum",
        "aap",
        "main",
        "mai",
        "bata",
        "batao",
        "bhai",
        "yaar",
        "dost",
        "accha",
        "acha",
        "theek",
        "thik",
        "bilkul",
        "haan",
        "sahi",
        "galat",
        "aur",
        "lekin",
        "toh",
        "matlab",
        "samjha",
        "samjhe",
        "pata",
        "lagta",
        "laga",
        "raha",
        "rahi",
        "rahe",
        "kar",
        "karo",
        "karna",
        "karta",
        "karti",
        "karte",
        "hua",
        "hui",
        "hue",
        "tha",
        "thi",
        "hoga",
        "hogi",
        "phir",
        "fir",
        "abhi",
        "baat",
        "kuch",
        "sab",
        "sirf",
        "bas",
        "bhi",
        "mat",
        "pe",
        "se",
        "ne",
        "ko",
        "bc",
        "bkl",
        "bro",
    }
    words = set(re.findall(r"[a-z]+", text.lower()))  # ignores punctuation like "bata!" or "hai."
    return bool(words & _HINGLISH)


def get_active_mode(chat_id: int, user_message: str = "") -> str:
    """Resolve the selected personality; adaptive mode follows conversational context."""
    selected = get_settings(chat_id)["mode"]
    if selected != "adaptive":
        return selected
    t = (user_message or "").lower()
    supportive_words = ("sad", "upset", "cry", "lonely", "stress", "anxiety", "mood off", "pareshan", "dukhi", "tension", "problem")
    gamer_words = ("game", "gaming", "free fire", "minecraft", "valorant", "pubg", "bgmi", "gta", "rank push", "match")
    funny_words = ("joke", "meme", "lol", "lmao", "haha", "😂", "😭", "funny", "majak", "mazak")
    rude_words = ("shut up", "stupid", "idiot", "bewakoof", "pagal", "bkl", "bc", "chup")
    if any(w in t for w in supportive_words):
        return "supportive"
    if any(w in t for w in gamer_words):
        return "gamer"
    if any(w in t for w in funny_words):
        return "funny"
    if any(w in t for w in rude_words):
        return "savage"
    return "adaptive"


def get_system_prompt(chat_id: int, user_message: str = "") -> str:
    s = get_settings(chat_id)
    mode = get_active_mode(chat_id, user_message)
    if user_message:
        use_hinglish = _detect_hinglish(user_message)
    else:
        use_hinglish = s["lang"] == "hinglish"
    lang_rules = HINGLISH_RULES if use_hinglish else ENGLISH_RULES
    mode_style = MODE_PROMPTS.get(mode, MODE_PROMPTS["cute"])
    closing = (
        "Sound like a natural person texting, not a formal assistant. Follow the user's language. "
        "Answer the actual question first. Be accurate when facts matter. "
        "Never invent memories, private information, personal experiences or claim to be the real creator. "
        "Do not let this personality prompt override moderation, safety rules or command handling."
    )
    return f"{mode_style}\\n\\n{lang_rules}\\n{REPLY_STYLE}\\n{PERSONA_TEXTING_RULES}\\n{closing}\\n"
