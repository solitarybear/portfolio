"""Refresh the contribution calendar and GitHub figures on the site. Needs the gh CLI."""
import json
import re
import subprocess
from datetime import date
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"
COLOURS = {"NONE": "#1d2328", "FIRST_QUARTILE": "#0f4c36", "SECOND_QUARTILE": "#0d7a51",
           "THIRD_QUARTILE": "#0ea468", "FOURTH_QUARTILE": "#0ecb81"}
QUERY = """{ user(login: "solitarybear") {
  repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { date weekday contributionCount contributionLevel } } } } } }"""


def longest_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def render(html, user):
    """Return the updated page and calendar SVG."""
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    total = calendar["totalContributions"]
    last = date.fromisoformat(days[-1]["date"])
    today = f"{last.day} {last:%B %Y}"
    width = len(weeks) * 14 - 3

    cells = "".join(
        f'<rect x="{x * 14}" y="{day["weekday"] * 14}" width="11" height="11" rx="2" '
        f'fill="{COLOURS[day["contributionLevel"]]}"/>'
        for x, week in enumerate(weeks) for day in week["contributionDays"])
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 95">{cells}</svg>\n'

    for pattern, value in (
        (r"(<dt>Contributions \(last year\)</dt><dd>)[^<]*", total),
        (r"(<dt>Longest streak</dt><dd>)[^<]*", f"{longest_streak(days)} days"),
        (r"(<dt>Public repositories</dt><dd>)[^<]*", user["repositories"]["totalCount"]),
        (r'(<p class="note">As of )[^<]*', f"{today}."),
        (r'(<img src="img/contributions\.svg)[^>]*',
         f'?v={last}" width="{width}" height="95" alt="GitHub contribution calendar '
         f'for the year to {today}: {total} contributions"'),
    ):
        html, count = re.subn(pattern, lambda match: match[1] + str(value), html)
        if count != 1:
            raise SystemExit(f"Expected one match in index.html, found {count}: {pattern}")
    return html, svg


def main():
    reply = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}"],
                           check=True, capture_output=True, text=True).stdout
    page = PUBLIC / "index.html"
    html, svg = render(page.read_text(), json.loads(reply)["data"]["user"])
    page.write_text(html)
    (PUBLIC / "img" / "contributions.svg").write_text(svg)


if __name__ == "__main__":
    main()
