import requests
import time

API_URL = "https://api.ftcscout.org/graphql"
EVENT_CODE = "USORCMP"
SEASON = 2025

event_query = """
query ($season: Int!, $code: String!) {
  eventByCode(season: $season, code: $code) {
    teams {
      team {
        number
        name
      }
    }
  }
}
"""

event_variables = {"season": SEASON, "code": EVENT_CODE}
response = requests.post(API_URL, json={"query": event_query, "variables": event_variables})
data = response.json()

if "errors" in data:
    print(data["errors"])
    exit(1)

teams = data["data"]["eventByCode"]["teams"]
print(f"Getting best OPRs for {len(teams)} teams from event '{EVENT_CODE}'...\n")

team_query = """
query ($number: Int!, $season: Int!) {
  teamByNumber(number: $number) {
    name
    number
    events(season: $season) {
      stats {
        ... on TeamEventStats2025 {
          opr {
            totalPoints
          }
        }
      }
    }
  }
}
"""

allteams = []

for team_info in teams:
    number = team_info["team"]["number"]
    team_vars = {"number": number, "season": SEASON}

    team_response = requests.post(API_URL, json={"query": team_query, "variables": team_vars})
    team_data = team_response.json()["data"]["teamByNumber"]

    name = team_data["name"]
    best_opr = 0.0

    for e in team_data["events"]:
        stats = e.get("stats")
        if stats and stats.get("opr") and stats["opr"]["totalPoints"] is not None:
            best_opr = max(best_opr, stats["opr"]["totalPoints"])

    allteams.append([name, number, best_opr])
    time.sleep(0.2)

# Sort once
allteams.sort(key=lambda t: t[2], reverse=True)

for i, (name, number, opr) in enumerate(allteams, start=1):
    print(f"{i:<3} | {name:<35} | {number:<6} | OPR: {opr:.2f}")
