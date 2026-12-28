"""Read only daily totals. Never print credentials or raw API errors."""
import datetime as dt
import json
import subprocess
import urllib.error
import urllib.request

LIMIT = 65536
QUERY = """
query($from: DateTime!, $to: DateTime!) {
  viewer {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(today):
    token = subprocess.check_output(
        ["gh", "auth", "token", "--hostname", "github.com"],
        timeout=5, stderr=subprocess.DEVNULL, text=True
    ).strip()
    if not token:
        raise ValueError("auth")
    variables = {"from": f"{today - dt.timedelta(days=30)}T00:00:00Z",
                 "to": f"{today}T23:59:59Z"}
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps(dict(query=QUERY, variables=variables)).encode(),
        {"Authorization": "Bearer " + token, "Content-Type": "application/json",
         "User-Agent": "omarchy-github-contributions"})
    with urllib.request.build_opener(NoRedirect).open(req, timeout=12) as response:
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("size")
    return json.loads(raw)


def calendar(data, today):
    if data.get("errors"):
        raise ValueError("graphql")
    weeks = data["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    if len(weeks) > 7:
        raise ValueError("weeks")
    counts = {}
    for week in weeks:
        if len(week["contributionDays"]) > 7:
            raise ValueError("days")
        for day in week["contributionDays"]:
            date = dt.date.fromisoformat(day["date"])
            count = day["contributionCount"]
            if date in counts or type(count) is not int or not 0 <= count <= 2147483647:
                raise ValueError("count")
            counts[date] = count
    dates = [today - dt.timedelta(days=i) for i in reversed(range(30))]
    return [{"date": d.isoformat(), "count": counts[d]} for d in dates]


if __name__ == "__main__":
    try:
        today = dt.date.today()
        print(json.dumps(calendar(fetch(today), today)))
    except FileNotFoundError:
        print('"missing"')
    except subprocess.CalledProcessError:
        print('"auth"')
    except urllib.error.HTTPError as error:
        print('"auth"' if error.code == 401 else '"failed"')
    except Exception:
        print('"failed"')
