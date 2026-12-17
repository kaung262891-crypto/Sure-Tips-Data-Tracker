
import os
import logging
import requests
from datetime import datetime, timezone
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes
)

# CONFIGURATION
FOOTBALL_DATA_TOKEN = os.getenv("FOOTBALL_DATA_TOKEN")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

BASE_URL = "https://api.football-data.org/v4"

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

def api_get(endpoint, params=None):
    if not FOOTBALL_DATA_TOKEN:
        raise ValueError("FOOTBALL_DATA_TOKEN is missing")

    headers = {
        "X-Auth-Token": FOOTBALL_DATA_TOKEN
    }

    response = requests.get(
        BASE_URL + endpoint,
        headers=headers,
        params=params,
        timeout=30
    )

    if response.status_code != 200:
        raise Exception(
            f"Football API Error {response.status_code}: "
            f"{response.text[:300]}"
        )

    return response.json()


def get_matches(params=None):
    data = api_get("/matches", params)
    return data.get("matches", [])


def match_text(matches):
    if not matches:
        return "⚽ ပွဲစဉ်မရှိသေးပါ။"

    lines = ["⚽ SURE TIPS - MATCH CENTER ⚽\n"]

    for match in matches[:20]:
        home = match.get("homeTeam", {}).get("name", "Home")
        away = match.get("awayTeam", {}).get("name", "Away")

        status = match.get("status", "")
        utc_time = match.get("utcDate", "")

        try:
            match_time = datetime.fromisoformat(
                utc_time.replace("Z", "+00:00")
            ).strftime("%H:%M UTC")
        except Exception:
            match_time = "Time N/A"

        score = match.get("score", {}).get("fullTime", {})
        home_score = score.get("home")
        away_score = score.get("away")

        if home_score is not None and away_score is not None:
            result = f"{home_score} - {away_score}"
        else:
            result = "VS"

        competition = match.get(
            "competition", {}
        ).get("name", "Unknown League")

        lines.append(
            f"🏆 {competition}\n"
            f"⚽ {home} {result} {away}\n"
            f"🕒 {match_time}\n"
            f"📌 {status}\n"
        )

    return "\n".join(lines)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        "🔥 WELCOME TO SURE TIPS BOT 🔥\n\n"
        "⚽ Football Match Center\n\n"
        "/today - Today's Matches\n"
        "/live - Live Matches\n"
        "/results - Finished Matches\n"
        "/table - Premier League Table\n"
        "/help - Help\n\n"
        "Powered by Football-Data API"
    )
    await update.message.reply_text(message)


async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        today_date = datetime.now(timezone.utc).date().isoformat()

        matches = get_matches({
            "dateFrom": today_date,
            "dateTo": today_date
        })

        await update.message.reply_text(
            match_text(matches)
        )

    except Exception as e:
        logging.exception("TODAY ERROR")
        await update.message.reply_text(f"❌ {str(e)}")


async def live(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        matches = get_matches({
            "status": "LIVE,IN_PLAY,PAUSED"
        })

        await update.message.reply_text(
            match_text(matches)
        )

    except Exception as e:
        logging.exception("LIVE ERROR")
        await update.message.reply_text(f"❌ {str(e)}")


async def results(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        today_date = datetime.now(timezone.utc).date().isoformat()

        matches = get_matches({
            "dateFrom": today_date,
            "dateTo": today_date,
            "status": "FINISHED"
        })

        await update.message.reply_text(
            match_text(matches)
        )

    except Exception as e:
        logging.exception("RESULTS ERROR")
        await update.message.reply_text(f"❌ {str(e)}")


async def table(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        competition = "PL"

        if context.args:
            competition = context.args[0].upper()

        data = api_get(
            f"/competitions/{competition}/standings"
        )

        standings = data.get("standings", [])

        if not standings:
            await update.message.reply_text(
                "❌ Standings မရရှိပါ။"
            )
            return

        lines = [
            f"🏆 {data.get('competition', {}).get('name', competition)}"
            "\n📊 LEAGUE TABLE\n"
        ]

        for team in standings[0].get("table", [])[:20]:
            lines.append(
                f"{team.get('position')}. "
                f"{team.get('team', {}).get('name')} - "
                f"{team.get('points')} Pts"
            )

        await update.message.reply_text("\n".join(lines))

    except Exception as e:
        logging.exception("TABLE ERROR")
        await update.message.reply_text(f"❌ {str(e)}")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚽ SURE TIPS BOT COMMANDS\n\n"
        "/start\n"
        "/today\n"
        "/live\n"
        "/results\n"
        "/table\n"
        "/table PL\n"
        "/table PD\n"
        "/table BL1"
    )


async def error_handler(update, context):
    logging.error("BOT ERROR: %s", context.error)


def main():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN is missing")

    if not FOOTBALL_DATA_TOKEN:
        raise ValueError("FOOTBALL_DATA_TOKEN is missing")

    app = ApplicationBuilder().token(
        TELEGRAM_BOT_TOKEN
    ).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("today", today))
    app.add_handler(CommandHandler("live", live))
    app.add_handler(CommandHandler("results", results))
    app.add_handler(CommandHandler("table", table))
    app.add_handler(CommandHandler("help", help_command))

    app.add_error_handler(error_handler)

    print("🔥 SURE TIPS BOT STARTED!")
    print("Telegram bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
  
