# Telegram Bot

A Telegram bot that generates creative insults using AI.

## Features

- Generates human-like insults using OpenAI GPT
- Commands: /hi, /zalupa, /say, /info
- Responds to messages with insults
- Saves chat IDs for restart notifications

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set environment variables:
   - `TELEGRAM_TOKEN`: Your Telegram bot token
   - `OPENAI_API_KEY`: Your OpenAI API key
4. Run: `python bot.py`

## Deployment to Railway

1. Create a Railway account at https://railway.app
2. Connect your GitHub repository
3. Set environment variables in Railway dashboard:
   - TELEGRAM_TOKEN
   - OPENAI_API_KEY
4. Deploy

The bot will run 24/7 on Railway.