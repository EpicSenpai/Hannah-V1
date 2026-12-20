Hannah AI

An expressive AI companion for Telegram.

Natural conversations. Adaptive personalities. Powered by Groq.

""Python" (https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)" (https://python.org)
""Telegram" (https://img.shields.io/badge/Platform-Telegram-26A5E4?logo=telegram&logoColor=white)" (https://telegram.org)
""Groq" (https://img.shields.io/badge/AI-Groq-F55036)" (https://groq.com)
""License" (https://img.shields.io/badge/Project-Fan%20Made-lightgrey)" (#disclaimer)

---

Overview

Hannah AI is a customizable Telegram chatbot designed for natural, expressive conversations.

Powered by Groq, it supports conversational context, multiple personality styles and Hinglish/English language matching.

The goal is simple: create a chatbot that feels engaging, responds naturally and adapts to the conversation.

Features

Feature| Description
Natural conversations| Short, context-aware replies
Adaptive personality| Changes tone based on conversation
Multiple modes| Different conversational styles
Language matching| Hinglish and English support
Conversation history| Maintains recent chat context
Groq integration| AI-powered response generation
Telegram integration| Works through Telegram chats
Customizable prompts| Personalize the AI behaviour

Personality Modes

Mode| Style
Adaptive| Context-aware personality
Cute| Cheerful and sweet
Chill| Relaxed and casual
Funny| Humorous and entertaining
Savage| Bold and witty
Shy| Quiet and reserved
Supportive| Helpful and encouraging
Gamer| Gaming conversations
Playful| Friendly teasing
Chaotic| Energetic and random
Rude| Playfully blunt
Baddie| Confident and sassy
Cold| Calm and reserved

Default personality: Adaptive

Tech Stack

- Python
- Telegram Bot API
- Groq API
- Docker
- Render deployment support

Installation

1. Clone the repository

git clone YOUR_REPOSITORY_URL
cd YOUR_REPOSITORY_NAME

2. Install dependencies

pip install -r requirements.txt

3. Configure environment

Create your environment file:

cp .env.example .env

Add the required credentials using the variable names from ".env.example".

4. Start the bot

Run the project's configured Python entry point.

Environment Variables

Variable| Description
TELEGRAM_BOT_TOKEN| Telegram bot token
GROQ_API_KEY| Groq API key

Keep your ".env" file private. Never publish API keys on GitHub.

Deployment

Hannah AI supports deployment using the project's configured deployment files.

For Render deployment:

1. Connect your GitHub repository.
2. Configure the required environment variables.
3. Use the deployment configuration provided in the repository.
4. Deploy the service and inspect its logs.

Project Structure

Hannah-AI/
├── bot/
├── docs/
├── .env.example
├── requirements.txt
├── Dockerfile
├── render.yaml
└── README.md

See the repository for the complete source structure.

Disclaimer

Hannah AI is an unofficial, fan-made AI project inspired by broad public creator themes.

It is not the real Hannah Owo, is not affiliated with her and does not represent her personal views or private life.

Credits

The project uses the original Mikasa Bot project as its architectural foundation.

Special thanks to its original developer, Ayush, for the base project.

Hannah AI has been independently customized with its own identity, personality system and user-facing experience.

---

<p align="center">
  <sub>Hannah AI · Built with Python and Groq</sub>
</p>
