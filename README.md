# Hannah-Inspired Fan AI Telegram Bot

A customizable Telegram group bot built on the supplied Mikasa project architecture. The original framework is retained as the foundation for Telegram handling, games, storage, moderation and deployment; the chat identity, personality prompts, settings menu and user-facing About screen have been redesigned.

**Identity:** This is a fan-made AI character inspired by broad public creator themes. It is not Hannah Owo, not official, and must not claim to be her. It does not copy private messages, private-life information, or exact voice/script performances.

## Personality engine

- **Adaptive**: reads conversational context and shifts between supportive, gamer, funny, playful and other tones.
- **Cute, Rude, Savage, Shy, Chaotic, Chill, Gamer, Supportive, Playful, Funny, Baddie, Cold**.
- Hinglish/English language matching.
- Conversation history retained by the underlying bot.
- Short, varied Telegram-style replies without repetitive catchphrases or robotic boilerplate.
- No sexual content, romantic roleplay, jealousy, possessiveness or intimate pet names.

The default mode is **Adaptive**. Users can choose a fixed style from Settings → Personality.

## Setup

The original `.env.example`, dependency list, deployment files and architecture documentation are retained. Configure the Telegram bot token and Groq API key in `.env`, install the dependencies, then run the original entry point shown below.

#### 𝓜𝓲𝓴𝓪𝓼𝓪 𝓑𝓸𝓽

![Typing SVG](https://readme-typing-svg.demolab.com?font=Dancing+Script&size=28&duration=3000&pause=1000&color=FF8FC7&center=true&vCenter=true&width=640&lines=Games%2C+economy+and+moderation+in+one+bot;Chat+with+her+in+any+group;Built+for+Telegram+groups)

[![Telegram](https://img.shields.io/badge/Telegram-@Ig__MikasaBot-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Ig_MikasaBot)
[![Welcome Video](https://img.shields.io/badge/▶%20Watch-Welcome%20Video-FF8FC7?style=for-the-badge&logoColor=white)](bot/assets/welcome/welcome.mp4)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-3.31-2CA5E0?style=for-the-badge)

<a href="bot/assets/welcome/welcome.mp4">
  <img src="docs/welcome-poster.jpg" width="560" alt="Welcome video: Welcome to Mikasa Bot" />
</a>

*Click the picture to watch the welcome video.*

</div>

---

## 💖 About

Mikasa is a group-chat Telegram bot with games, a Bits economy, moderation tools, and an admin panel. She replies to people in chat, runs games in the group, and gives admins the tools to keep it tidy.

## Fan-made AI personality

This build's default chat personality is a **fan-made AI character broadly inspired by Hannah Owo's public creator content**. It is not Hannah Owo, is not official, and must disclose that when asked. The prompt uses broad public-facing themes (playful internet humour, gaming/Just Chatting, cosplay/makeup culture) rather than copying private messages or exact speech. Adult-only material and private information are excluded.

Research notes: `docs/HANNAH_INSPIRED_PERSONA.md`.

## ✨ Features

- **Chat replies.** Mention her by @username or her name and she answers, with optional text-to-speech.
- **Party games.** Tic-tac-toe, Four Dots, Rapid Typing, Hush and a bomb game, plus links to the Ludo Mini App and the UNO bot.
- **Word games.** Scramble, WordSeek, Emoji Guess and WordChain, using a list of about 5,700 everyday English words.
- **Bits economy.** Earn, spend and gamble Bits, with a shop, a leaderboard and a daily puzzle.
- **Moderation.** Mass kick, ban, promote, demote, lock mentions, and tools to find zombie accounts.
- **Broadcasts.** Message users and groups with `/cast`, and capture messages with `/capture`.
- **Admin panel.** Manage settings, groups and bot rights from one menu.
- **Quotes and fun.** The `/q` feature, couple search, stickers and fun meters.

## 🧰 Tech stack

| Layer | Technology |
| --- | --- |
| Bot framework | aiogram 3 |
| User account | Telethon (MTProto, for member lists and `/q`) |
| AI | Groq (chat and riddles), Gemini (text-to-speech and search) |
| Storage | JSON files, or MongoDB through `MONGODB_URI` |
| Hosting | Render (Python web service with `/health`) |

## 🗂️ Layout

```
bot/
  mikasa_bot.py          Entry point. Feature modules load in order, and that order is handler order.
  mikasa_parts/          Bot features, one area per module or package
  games/                 Standalone games and the /q quote feature
  assets/                Images, the welcome video and section artwork
  data/                  Emoji puzzle bank and emoji reference table
docs/
  ARCHITECTURE.md        How the code is organised. Read before editing.
  PERSISTENCE.md         How data is stored.
tests/                   Unit, static and import tests
tools/                   Helper scripts (word list builder, session maker)
render.yaml              Render deployment config
requirements.txt         Python packages
```

A feature split into parts is a package: `__init__.py` imports the parts in order.

## 🚀 Run locally

```bash
pip install -r requirements.txt
cp .env.example .env         # then fill in your values; never commit .env
python -u -m bot.mikasa_bot  # run from the repository root
```

## ⚙️ Configuration

Every setting is an environment variable. The full list is in `.env.example`.

- `BOT_TOKEN` is required.
- Without `MONGODB_URI`, the bot stores data in JSON files under `DATA_DIR`. If `DATA_DIR` is not set, that is the `bot/` folder.
- MTProto is optional. Leave `API_ID` and `API_HASH` empty and it stays off. Set them to turn on the bot login for member lists, `/q` and @username lookups. Also set `MTPROTO_USER_SESSION` (from `tools/make_session.py`) for full member lists from a user account.
- Groq, Gemini and other AI keys are optional. Add more keys to spread the load.

## ☁️ Deploy on Render

1. Push this folder to a GitHub repository.
2. In Render, choose **New → Blueprint** and select the repository. Render reads `render.yaml`.
3. Fill in the secret environment variables in the Render dashboard. Never commit them.
4. Deploy. The health check is `/health`.

For persistent data, point `DATA_DIR` at a persistent disk (for example `/data`) so data survives redeploys. With `MONGODB_URI` set, live data is kept in MongoDB (database `MONGODB_DB`, default `mikasa`).

## 🧪 Tests

```bash
python -m unittest discover -t . -s tests -v
```

Run from the repository root. The tests run offline and cannot send messages.

- **Game and economy logic:** Bits, economy, game rules and game content.
- **Structure and imports:** split features resolve, and handlers register in the recorded order.
- **Data layer:** round-trips, restarts, atomic writes, corrupt-file handling and `/cleardb`.
- **Static checks:** files compile, imports resolve, requirements are listed, and no tokens are written into the code.

## 📚 Word lists

`bot/data/common_words.txt` holds about 5,700 everyday English words (3 to 10 letters). To rebuild it:

```bash
pip install wordfreq faker cmudict
python tools/build_common_words.py
```

## 🧹 Caches and data

- `bot/emoji/` holds emoji images that `/q` downloads once. It is safe to delete at any time.
- In-memory caches are cleared on restart.
- The JSON data files hold live player balances and game history, so they are not part of the repository. The bot starts empty if they are missing.

## 🔒 Security

Never commit `.env`, bot tokens, API keys, or the MTProto session string. The session is stored as a data set (`mtproto_session`), not as a file in the repo.

---

<div align="center">

*Say hi to Mikasa.*

</div>

## 🐳 Run with Docker

1. Copy `.env.example` to `.env` and fill in your values.
2. Start the bot (build and run in one step):

```bash
docker compose up -d --build
```

- Logs: `docker compose logs -f mikasa`
- Stop: `docker compose down`
- Update after a code change: `docker compose up -d --build`

Data is kept in the `./data` folder on your machine.
