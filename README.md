# Aman Agarwal · Portfolio

Personal portfolio focused on AI, machine learning, and practical software.

**[Visit solitarybear.com](https://solitarybear.com/)**

## About

The site brings together selected projects, research experience, education, skills, and open-source contributions. It includes work in multimodal learning and computer vision, Python desktop applications, and a merged contribution to [Haystack](https://github.com/deepset-ai/haystack/pull/13576).

The design is a dark page with a side navigation and cards.

## Built with

- Semantic HTML, CSS and small local scripts
- Google Fonts
- Cloudflare Pages hosting with GitHub integration
- Python's standard library for local checks

The contact form opens a draft in the visitor’s email app. The direct email link also works without JavaScript. The résumé buttons open the PDF on Google Drive.

## Run locally

From the repository root:

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

Open [localhost:8000](http://localhost:8000). Stop the server with Ctrl+C. If port 8000 is already in use, choose another port, such as 8001.

## Project structure

```text
public/             Website pages, styles, icon, and hosting headers
  index.html        Portfolio content
  styles.css        Responsive styling
  img/              Icons, photo, background and contribution calendar (refreshed daily)
  404.html          Missing-page screen
scripts/            Daily refresh of the GitHub calendar and figures
tests/              Link, content, and metadata checks
docs/deployment.md  Hosting and custom-domain notes
```

## Maintenance

Edit `public/index.html` for content and `public/styles.css` for appearance. Project descriptions, pull request statuses and CodeChef figures are maintained manually. The GitHub calendar and figures are refreshed once a day by `.github/workflows/update-stats.yml`, which commits to `main`, so pull before you push. To run it by hand: `python3 scripts/update_stats.py` (needs the GitHub CLI).

Run the checks before publishing:

```bash
python3 -B -m unittest discover -s tests -v
```

See [deployment documentation](docs/deployment.md) for the hosting configuration, domain setup, and update workflow.
