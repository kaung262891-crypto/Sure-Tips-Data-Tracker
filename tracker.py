
import os
import json
import urllib.request
from datetime import datetime, timedelta, timezone

API_TOKEN = os.getenv("FOOTBALL_DATA_TOKEN")
BASE_URL = "https://api.football-data.org/v4"

MYANMAR_TZ = timezone(timedelta(hours=6, minutes=30))


def get_matches():
    if not API_TOKEN:
        print("ERROR: FOOTBALL_DATA_TOKEN is missing.")
        return

    today = datetime.now(MYANMAR_TZ).date()

    params = f"?dateFrom={today}&dateTo={today}"
    url = BASE_URL + "/matches" + params

    request = urllib.request.Request(
        url,
        headers={"X-Auth-Token": API_TOKEN}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

        matches = data.get("matches", [])

        print("SURE TIPS - FOOTBALL DATA")
        print("DATE:", today)
        print("=" * 35)

        if not matches:
            print("No matches found today.")
            return

        for match in matches:
            home = match["homeTeam"].get("name", "Unknown")
            away = match["awayTeam"].get("name", "Unknown")
            status = match.get("status", "UNKNOWN")

            utc_time = datetime.fromisoformat(
                match["utcDate"].replace("Z", "+00:00")
            )
            local_time = utc_time.astimezone(MYANMAR_TZ)

            score = match.get("score", {}).get("fullTime", {})
            home_score = score.get("home")
            away_score = score.get("away")

            print(f"\n{home} vs {away}")
            print("Time:", local_time.strftime("%H:%M"), "MMT")
            print("Status:", status)

            if home_score is not None and away_score is not None:
                print(f"Score: {home_score} - {away_score}")

            print("-" * 35)

        except Exception as error:    except Exception as error:
        print("API ERROR:", error)
        if hasattr(error, "read"):
            print("API RESPONSE:", error.read().decode("utf-8", errors="replace"))
        
