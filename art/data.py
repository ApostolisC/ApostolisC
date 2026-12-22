"""Reads the public numbers from GitHub. Standard library only.

Every query asks for public repositories explicitly, so running this with a
personal token gives the same result as running it in GitHub Actions.
"""

import datetime as dt
import json
import re
import time
import urllib.error
import urllib.request

LOGIN = "ApostolisC"
PROJECT = ("DockVault", "vault")
ALSO_COUNT = [("DockVault", "desktop"), ("DockVault", "verify")]  # for the language share


def ask(token, query, missing_ok=False, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-art"},
    )
    for wait in (5, 30, None):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                answer = json.load(response)
            break
        except (urllib.error.URLError, TimeoutError) as problem:  # try again if GitHub is busy, but not if it said no
            if wait is None or getattr(problem, "code", 500) < 500:
                raise
            time.sleep(wait)
    errors = [e for e in answer.get("errors", []) if not (missing_ok and e.get("type") == "NOT_FOUND")]
    if errors:
        raise RuntimeError("; ".join(e.get("message", "unknown error") for e in errors))
    return answer["data"]


def contributions(token):
    data = ask(token, """query($login: String!) { user(login: $login) { contributionsCollection {
        contributionYears
        contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }""",
               login=LOGIN)["user"]["contributionsCollection"]
    calendar = data["contributionCalendar"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for week in calendar["weeks"] for d in week["contributionDays"]]

    first, last = min(data["contributionYears"]), max(data["contributionYears"])
    parts = " ".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") '
        "{ contributionCalendar { totalContributions } }" for y in range(first, last + 1))
    years = ask(token, f"query($login: String!) {{ user(login: $login) {{ {parts} }} }}", login=LOGIN)["user"]
    return {"days": days, "total": calendar["totalContributions"],
            "years": [(y, years[f"y{y}"]["contributionCalendar"]["totalContributions"])
                      for y in range(first, last + 1)]}


def releases(token):
    owner, name = PROJECT
    found, cursor = [], None
    while True:
        page = ask(token, """query($owner: String!, $name: String!, $after: String) {
            repository(owner: $owner, name: $name) {
              releases(first: 100, after: $after, orderBy: {field: CREATED_AT, direction: DESC}) {
                pageInfo { hasNextPage endCursor } nodes { tagName publishedAt isDraft isPrerelease } } } }""",
                   owner=owner, name=name, after=cursor)["repository"]["releases"]
        found += [r for r in page["nodes"] if r["publishedAt"] and not r["isDraft"] and not r["isPrerelease"]]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    found = [(dt.date.fromisoformat(r["publishedAt"][:10]), r["tagName"]) for r in found]
    return sorted(found, key=lambda r: r[0], reverse=True)


def highlights(token, want=6):
    """The "In short" list of the newest release that has one."""
    owner, name = PROJECT
    nodes = ask(token, """query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) {
        releases(first: 10, orderBy: {field: CREATED_AT, direction: DESC}) {
          nodes { tagName publishedAt isDraft isPrerelease description } } } }""",
                owner=owner, name=name)["repository"]["releases"]["nodes"]
    for release in nodes:
        if release["isDraft"] or release["isPrerelease"]:
            continue
        section = re.search(r"^#{2,4}\s+In short\s*$(.*?)(?=^#{1,4}\s|\Z)", release["description"] or "",
                            re.M | re.S | re.I)
        items = re.findall(r"^[-*]\s+(.*(?:\n[ \t]+\S.*)*)", section.group(1), re.M) if section else []
        if len(items) >= 3:
            return {"tag": release["tagName"], "date": dt.date.fromisoformat(release["publishedAt"][:10]),
                    "items": [plain(i) for i in items[:want]]}
    return None


def plain(markdown):
    """One Markdown bullet as (lead, rest): the bold opening words, and what follows."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"\s+", " ", markdown)).replace("`", "").strip()
    lead = re.match(r"\*\*(.+?)\*\*", text)
    rest = text[lead.end():] if lead else text
    return (lead.group(1) if lead else "", rest.replace("**", ""))


def languages(token):
    """Share of each language in the public code, by bytes."""
    fields = "languages(first: 30) { edges { size node { name } } }"
    extra = " ".join(f'r{i}: repository(owner: "{o}", name: "{n}") {{ {fields} }}'
                     for i, (o, n) in enumerate([PROJECT, *ALSO_COUNT]))
    data = ask(token, f"""query($login: String!) {{ user(login: $login) {{
        repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {{ nodes {{ {fields} }} }} }}
        {extra} }}""", missing_ok=True, login=LOGIN)
    repos = data["user"]["repositories"]["nodes"] + [v for k, v in data.items() if k != "user" and v]
    sizes = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    whole = sum(sizes.values()) or 1
    return sorted(((n, s / whole) for n, s in sizes.items()), key=lambda p: -p[1])


def longest_streak(days):
    best, start, length = (0, None, None), None, 0
    for i, (date, count) in enumerate(days):
        if count:
            start, length = (date, 1) if not length else (start, length + 1)
            if length > best[0]:
                best = (length, start, date)
        elif i < len(days) - 1:  # today may still be empty without ending a streak
            length = 0
    return best


def collect(token):
    year = contributions(token)
    days = year["days"]
    weekdays = [0] * 7
    for date, count in days:
        weekdays[date.weekday()] += count
    return {**year, "weekdays": weekdays, "streak": longest_streak(days),
            "busiest": max(days, key=lambda d: (d[1], d[0])), "releases": releases(token),
            "highlights": highlights(token), "languages": languages(token),
            "now": dt.datetime.now(dt.timezone.utc)}
