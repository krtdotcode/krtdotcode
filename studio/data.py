"""GitHub activity data for the 06 · activity plate.

Primary source is the public contributions calendar (the exact numbers GitHub shows on the profile, including
private contributions when the owner has enabled that). Every page is validated: the per-day counts must add up
to the total in its header, otherwise the build stops and the last published plates stay live.
Fallbacks, in order: GraphQL contributionsCollection (needs a token), then the last good data.json.
"""
import datetime as dt
import html
import json
import os
import re
import time
import urllib.error
import urllib.request

API = "https://api.github.com"
UA = "krtdotcode-profile-builder"


class DataError(RuntimeError):
    pass


def _get(url, token=None, data=None, tries=3):
    headers = {"User-Agent": UA, "Accept": "text/html,application/json"}
    if token and url.startswith(API):
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == tries - 1:
                raise DataError(f"GET {url}: {e}") from e
            time.sleep(2 * (attempt + 1))


# ---------- public calendar ----------
def parse_calendar(page):
    """-> (days [(date, level, count)], header_total). Raises DataError if the page doesn't add up."""
    tips = {}
    for m in re.finditer(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.S):
        t = html.unescape(m.group(2)).strip()
        n = re.match(r"([\d,]+) contributions?", t)
        if n:
            tips[m.group(1)] = int(n.group(1).replace(",", ""))
        elif t.startswith("No contributions"):
            tips[m.group(1)] = 0
    days = []
    for m in re.finditer(r'<td\b([^>]*\bContributionCalendar-day\b[^>]*)>', page):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        if "data-date" not in a:
            continue
        if a.get("id") not in tips:
            raise DataError(f"no tooltip for {a.get('data-date')}")
        days.append((a["data-date"], int(a.get("data-level", 0)), tips[a["id"]]))
    days.sort()
    h = re.search(r'id="js-contribution-activity-description"[^>]*>(.*?)</h2>', page, re.S)
    if not h:
        raise DataError("calendar header not found")
    head = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h.group(1)))
    n = re.search(r"([\d,]+) contributions?", head)
    if not n:
        raise DataError(f"unexpected header: {head!r}")
    total = int(n.group(1).replace(",", ""))
    if not days:
        raise DataError("calendar has no days")
    if sum(d[2] for d in days) != total:
        raise DataError(f"calendar does not add up: days={sum(d[2] for d in days)} header={total}")
    return days, total


def calendar(user, start=None, end=None):
    q = f"?from={start}&to={end}" if start else ""
    return parse_calendar(_get(f"https://github.com/users/{user}/contributions{q}"))


# ---------- GraphQL fallback ----------
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def graphql_calendar(user, token, start=None, end=None):
    if not token:
        raise DataError("no token for GraphQL fallback")
    args = f'(from:"{start}T00:00:00Z", to:"{end}T23:59:59Z")' if start else ""
    q = ('query{user(login:"%s"){contributionsCollection%s{contributionCalendar{totalContributions '
         'weeks{contributionDays{date contributionCount contributionLevel}}}}}}') % (user, args)
    r = json.loads(_get(f"{API}/graphql", token, json.dumps({"query": q}).encode()))
    if r.get("errors"):
        raise DataError(f"GraphQL: {r['errors']}")
    cal = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = sorted((d["date"], LEVEL[d["contributionLevel"]], d["contributionCount"])
                  for w in cal["weeks"] for d in w["contributionDays"])
    return days, cal["totalContributions"]


# ---------- assemble ----------
def collect(user, token=None, today=None):
    today = today or dt.date.today()
    info = json.loads(_get(f"{API}/users/{user}", token))
    since = int(info["created_at"][:4])

    def cal(start=None, end=None):
        try:
            return calendar(user, start, end), "calendar"
        except DataError as e:
            print(f"  ! public calendar failed ({e}); trying GraphQL")
            return graphql_calendar(user, token, start, end), "graphql"

    (days, year_total), source = cal()
    per_year = {}
    for y in range(since, today.year + 1):
        (_, t), _src = cal(f"{y}-01-01", f"{y}-12-31")
        per_year[str(y)] = t
    return {
        "user": user,
        "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "source": source,
        "public_repos": info["public_repos"],
        "created_at": info["created_at"],
        "since": since,
        "per_year": per_year,
        "total_all_time": sum(per_year.values()),
        "past_year_total": year_total,
        "active_days": sum(1 for d in days if d[2] > 0),
        "days": days,
    }


def load(user, token=None, fallback=None, offline=False):
    """Fresh data, or the last good snapshot if GitHub can't be reached / doesn't validate."""
    if not offline:
        try:
            return collect(user, token), False
        except (DataError, KeyError, ValueError) as e:
            print(f"  ! live data unavailable: {e}")
    if fallback and os.path.exists(fallback):
        with open(fallback, encoding="utf-8") as fh:
            d = json.load(fh)
        print(f"  using last good data from {d.get('fetched_at')}")
        return d, True
    raise DataError("no live data and no fallback data.json")
