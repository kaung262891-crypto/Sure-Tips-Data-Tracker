
import os
import json
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone

# Football Data API
API_TOKEN = os.getenv("FOOTBALL_DATA_TOKEN")
BASE_URL = "https://api.football-data.org/v4"

# Myanmar Time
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
        headers={
            "X-Auth-Token": API_TOKEN,
            "Accept": "application/json"
        }
    )

    print("=" * 40)
    print("SURE TIPS - FOOTBALL DATA TRACKER")
    print("DATE:", today)
    print("=" * 40)

    try:
        with urllib.request.urlopen(
            request, timeout=30
        ) as response:

            data = json.loads(
                response.read().decode("utf-8")
            )

        matches = data.get("matches", [])

        print("Total Matches:", len(matches))
        print("-" * 40)

        if not matches:
            print("No matches found today.")
            return

        for match in matches:

            home = match.get(
                "homeTeam", {}
            ).get("name", "Unknown")

            away = match.get(
                "awayTeam", {}
            ).get("name", "Unknown")

            status = match.get(
                "status", "UNKNOWN"
            )

            utc_time = datetime.fromisoformat(
                match["utcDate"].replace("Z", "+00:00")
            )

            local_time = utc_time.astimezone(
                MYANMAR_TZ
            )

            score = match.get(
                "score", {}
            ).get("fullTime", {})

            home_score = score.get("home")
            away_score = score.get("away")

            competition = match.get(
                "competition", {}
            ).get("name", "Unknown Competition")

            print()
            print("Competition:", competition)
            print("Match:", home, "vs", away)
            print(
                "Time:",
                local_time.strftime("%Y-%m-%d %H:%M"),
                "MMT"
            )
            print("Status:", status)

            if home_score is not None and away_score is not None:
                print(
                    "Score:",
                    home_score,
                    "-",
                    away_score
                )
            else:
                print("Score: Not available yet")

            print("-" * 40)

    except urllib.error.HTTPError as error:

        print("API HTTP ERROR:", error.code)

        try:
            details = error.read().decode(
                "utf-8", errors="replace"
            )
            print("API RESPONSE:", details)
        except Exception:
            print("Could not read API error details.")

    except urllib.error.URLError as error:

        print("CONNECTION ERROR:", error.reason)

        except urllib.error.HTTPError as error:
        print("API HTTP ERROR:", error.code)
        print("API RESPONSE:", error.read().decode(
            "utf-8", errors="replace"
        ))

    except urllib.error.URLError as error:
        print("CONNECTION ERROR:", error.reason)

    except Exception as error:
        print("GENERAL ERROR:", str(error))

if __name__ == "__main__":
    get_matches()
