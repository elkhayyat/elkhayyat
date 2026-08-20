<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/card-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/card-light.svg" />
    <img src="./assets/card-dark.svg" alt="ahmed@elkhayyat — neofetch-style profile card" width="100%" />
  </picture>
</div>

<p align="center">
  <a href="https://elkhayyat.me" target="_blank">
    <img src="https://img.shields.io/badge/Website-elkhayyat.me-0A66C2?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Website" />
  </a>
  <a href="https://linkedin.com/in/elkhayyat" target="_blank">
    <img src="https://img.shields.io/badge/LinkedIn-elkhayyat-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  <a href="https://x.com/AHMEDELKHAYYAT" target="_blank">
    <img src="https://img.shields.io/badge/X-@AHMEDELKHAYYAT-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" />
  </a>
  <a href="mailto:info@elkhayyat.me">
    <img src="https://img.shields.io/badge/Email-info@elkhayyat.me-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" />
  </a>
</p>

## About

CTO with 11+ years of experience building software and scaling engineering teams, with a focus on
fintech and payments. I work across the full arc of a product, from architecture through delivery,
and I care about systems that stay maintainable as the team grows. Currently deepening my
expertise in machine learning.

- **Currently building** — MizaCapital &nbsp;·&nbsp; ezPayments &nbsp;·&nbsp; Qima &nbsp;·&nbsp; Agent-Isle
- **Open to** — collaboration on impactful engineering and AI/ML projects

<p align="left">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" height="40" alt="Python" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/django/django-plain.svg" height="40" alt="Django" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/typescript/typescript-original.svg" height="40" alt="TypeScript" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/javascript/javascript-original.svg" height="40" alt="JavaScript" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/react/react-original.svg" height="40" alt="React" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/vuejs/vuejs-original.svg" height="40" alt="Vue.js" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/dart/dart-original.svg" height="40" alt="Dart" />
  <img width="12" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/flutter/flutter-original.svg" height="40" alt="Flutter" />
</p>

## GitHub Activity

<p align="center">
  <img src="https://streak-stats.demolab.com?user=elkhayyat&locale=en&mode=daily&theme=dracula&hide_border=false&border_radius=5" height="180" alt="Contribution streak" />
</p>

<p align="center">
  <img src="https://github-readme-activity-graph.vercel.app/graph?username=elkhayyat&radius=16&theme=react&area=true" width="100%" alt="Contribution activity graph" />
</p>

## How the card at the top works

The card is a neofetch-style terminal panel rendered as two SVGs — one for GitHub's dark theme, one
for light — and regenerated every day by a workflow, so the stats stay current.

| Path | What it is |
| --- | --- |
| [`assets/profile.json`](assets/profile.json) | Every label and value on the card. Edit this to change what it says. |
| [`assets/ascii_art.txt`](assets/ascii_art.txt) | The ASCII art in the left panel. |
| [`scripts/generate_card.py`](scripts/generate_card.py) | Fetches the stats and renders `card-dark.svg` / `card-light.svg`. |
| [`scripts/ascii_art.py`](scripts/ascii_art.py) | Turns any image into ASCII art, if you'd rather use a picture. |
| [`.github/workflows/profile-card.yml`](.github/workflows/profile-card.yml) | Daily refresh, plus a rerun whenever the config or script changes. |

Render it locally:

```bash
GITHUB_TOKEN=<a token with read:user> python3 scripts/generate_card.py
```

Values in `profile.json` may reference any stat as a placeholder — `{repos}`, `{stars}`,
`{commits}`, `{followers}`, `{prs}`, `{issues}`, `{contributed}`, `{top_languages}` and
`{github_age}`. Without a token the script falls back to the last numbers cached in
`assets/stats.json`, so the card still renders. Private contributions are only counted when the
repository has a `PROFILE_TOKEN` secret holding a PAT with the `read:user` scope; otherwise the
workflow uses the built-in token and public data.

## Contact

Reach out at **info@elkhayyat.me**, or connect on
[LinkedIn](https://linkedin.com/in/elkhayyat) and [X](https://x.com/AHMEDELKHAYYAT).
