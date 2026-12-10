"""Refresh the contribution calendar and GitHub figures on the site. Needs the gh CLI."""
import hashlib
import json
import re
import subprocess
from datetime import date
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"
COLOURS = {"NONE": "#262d34", "FIRST_QUARTILE": "#0f4c36", "SECOND_QUARTILE": "#0d7a51",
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


def calendar_svg(weeks):
    """GitHub-style calendar: month and weekday labels, one square a day carrying its tooltip text."""
    parts = [f'<text x="0" y="{20 + row * 15 + 10}">{name}</text>' for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri"))]
    starts = [date.fromisoformat(week["contributionDays"][0]["date"]) for week in weeks]
    months = [(x, day) for x, day in enumerate(starts) if x == 0 or day.month != starts[x - 1].month]
    if len(months) > 1 and months[1][0] - months[0][0] < 3:
        months = months[1:]  # too narrow a first month would collide with the next label
    parts += [f'<text x="{34 + x * 15}" y="11">{day:%b}</text>' for x, day in months if x == 0 or x < len(weeks) - 2]
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            when, count = date.fromisoformat(day["date"]), day["contributionCount"]
            tip = f'{count or "No"} contribution{"" if count == 1 else "s"} on {when:%b} {when.day}, {when.year}'
            parts.append(f'<rect x="{34 + x * 15}" y="{20 + day["weekday"] * 15}" width="12" height="12" rx="2" '
                         f'fill="{COLOURS[day["contributionLevel"]]}" data-tip="{tip}"/>')
    width = 34 + len(weeks) * 15 - 3
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 122" fill="#b0b5bb" '
           f'font-family="IBM Plex Mono, monospace" font-size="11">{"".join(parts)}</svg>\n')
    return svg, width


def render(html, user):
    """Return the updated page and calendar SVG."""
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    total = calendar["totalContributions"]
    last = date.fromisoformat(days[-1]["date"])
    today = f"{last.day} {last:%B %Y}"
    svg, width = calendar_svg(weeks)
    version = hashlib.sha256(svg.encode()).hexdigest()[:8]  # browsers keep files for hours: new picture, new address

    for pattern, value in (
        (r"(<dt>Contributions \(last year\)</dt><dd>)[^<]*", total),
        (r"(<dt>Longest streak</dt><dd>)[^<]*", f"{longest_streak(days)} days"),
        (r"(<dt>Public repositories</dt><dd>)[^<]*", user["repositories"]["totalCount"]),
        (r'(<p class="note">As of )[^<]*', f"{today}."),
        (r'(<img src="img/contributions\.svg)[^>]*',
         f'?v={version}" width="{width}" height="122" alt="GitHub contribution calendar '
         f'for the year to {today}: {total} contributions"'),
        (r'(<span class="total"><span class="icon github"></span>)[^<]*', f"{total} contributions in the last year"),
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
