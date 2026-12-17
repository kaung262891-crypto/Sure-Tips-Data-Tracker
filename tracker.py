
import os
import json
import csv
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

# =================================
# SURE TIPS FOOTBALL DATA TRACKER
# =================================

API_TOKEN = os.getenv("FOOTBALL_DATA_TOKEN")

BASE_URL = "https://api.football-data.org/v4"

MMT = timezone(timedelta(hours=6, minutes=30))

DATA_DIR = "data"


def get_today():
    return datetime.now(MMT).date()


def fetch_matches():

    if not API_TOKEN:
        print("ERROR: FOOTBALL_DATA_TOKEN is missing.")
        return None

    today = get_today()

    params = urlencode({
        "dateFrom": today.isoformat(),
        "dateTo": today.isoformat()
    })

    url = f"{BASE_URL}/matches?{params}"

    request = urllib.request.Request(
        url,
        headers={
            "X-Auth-Token": API_TOKEN,
            "Accept": "application/json",
            "User-Agent": "Sure-Tips-Data-Tracker"
        }
    )

    try:

        print("Connecting to football-data.org...")

        with urllib.request.urlopen(
            request, timeout=30
        ) as response:

            data = json.loads(
                response.read().decode("utf-8")
            )

        print("API CONNECTION SUCCESS")

        return data.get("matches", [])

    except urllib.error.HTTPError as error:

        print("API HTTP ERROR:", error.code)

        details = error.read().decode(
            "utf-8", errors="replace"
        )

        print("API RESPONSE:", details)

        return None

    except urllib.error.URLError as error:

        print("CONNECTION ERROR:", error.reason)

        return None

    except Exception as error:

        print("GENERAL ERROR:", str(error))

        return None


def process_matches(matches):

    os.makedirs(DATA_DIR, exist_ok=True)

    today = get_today()

    match_records = []
    team_stats = {}

    print("\nSURE TIPS FOOTBALL DATA")
    print("DATE:", today)
    print("=" * 45)

    if not matches:
        print("No matches found today.")

    for match in matches:

        home = match.get("homeTeam") or {}
        away = match.get("awayTeam") or {}

        home_name = home.get("name") or "Unknown"
        away_name = away.get("name") or "Unknown"

        status = match.get("status", "UNKNOWN")

        utc_time = datetime.fromisoformat(
            match["utcDate"].replace("Z", "+00:00")
        )

        local_time = utc_time.astimezone(MMT)

        score = match.get("score") or {}
        full_time = score.get("fullTime") or {}

        home_score = full_time.get("home")
        away_score = full_time.get("away")

        print(f"\n{home_name} vs {away_name}")
        print("Time:", local_time.strftime("%H:%M"), "MMT")
        print("Status:", status)

        if home_score is not None and away_score is not None:
            print("Score:", home_score, "-", away_score)
        else:
            print("Score: Not available yet")

        print("-" * 45)

        record = {
            "date": str(today),
            "time_mmt": local_time.strftime("%H:%M"),
            "home_team": home_name,
            "away_team": away_name,
            "status": status,
            "home_score": home_score,
            "away_score": away_score
        }

        match_records.append(record)

        for name in [home_name, away_name]:

            if name not in team_stats:

                team_stats[name] = {
                    "team": name,
                    "played": 0,
                    "wins": 0,
                    "draws": 0,
                    "losses": 0,
                    "goals_for": 0,
                    "goals_against": 0
                }

        if (
            status == "FINISHED"
            and home_score is not None
            and away_score is not None
        ):

            h = team_stats[home_name]
            a = team_stats[away_name]

            h["played"] += 1
            a["played"] += 1

            h["goals_for"] += home_score
            h["goals_against"] += away_score

            a["goals_for"] += away_score
            a["goals_against"] += home_score

            if home_score > away_score:
                h["wins"] += 1
                a["losses"] += 1

            elif home_score < away_score:
                a["wins"] += 1
                h["losses"] += 1

            else:
                h["draws"] += 1
                a["draws"] += 1

    # SAVE MATCHES JSON

    json_file = f"{DATA_DIR}/matches_{today}.json"

    with open(json_file, "w", encoding="utf-8") as file:

        json.dump(
            match_records,
            file,
            ensure_ascii=False,
            indent=4
        )

    # SAVE MATCHES CSV

    csv_file = f"{DATA_DIR}/matches.csv"

    with open(
        csv_file, "w", newline="", encoding="utf-8"
    ) as file:

        fields = [
            "date",
            "time_mmt",
            "home_team",
            "away_team",
            "status",
            "home_score",
            "away_score"
        ]

        writer = csv.DictWriter(
            file, fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(match_records)

    # SAVE TEAM STATISTICS

    stats_file = f"{DATA_DIR}/team_stats.csv"

    with open(
        stats_file, "w", newline="", encoding="utf-8"
    ) as file:

        fields = [
            "team",
            "played",
            "wins",
            "draws",
            "losses",
            "goals_for",
            "goals_against"
        ]

        writer = csv.DictWriter(
            file, fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(team_stats.values())

    print("\n================================")
    print("TRACKER COMPLETED")
    print("Total matches:", len(match_records))
    print("JSON saved:", json_file)
    print("CSV saved:", csv_file)
    print("Team stats saved:", stats_file)
    print("================================")


def main():

    matches = fetch_matches()

    if matches is None:
        print("Tracker stopped because API request failed.")
        raise SystemExit(1)

    process_matches(matches)


if __name__ == "__main__":
    main()

