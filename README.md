# Status badges

Joke status badges for my repos. Six stages, from idea to production; each repo's README shows one. The red dot marks the current stage.

| Stage | Badge | Name |
|---|---|---|
| 1 | ![Status: Planning, stage 1 of 6. Had a brilliant idea at 2 AM](badges/planning.svg) | `planning` |
| 2 | ![Status: In Progress, stage 2 of 6. Claude is suffering](badges/in-progress.svg) | `in-progress` |
| 3 | ![Status: Code Review, stage 3 of 6. Looks too ugly](badges/code-review.svg) | `code-review` |
| 4 | ![Status: Refactoring, stage 4 of 6. Founder changed his mind](badges/refactoring.svg) | `refactoring` |
| 5 | ![Status: Ready to Launch, stage 5 of 6. Almost perfect, one more feature](badges/ready-to-launch.svg) | `ready-to-launch` |
| 6 | ![Status: Production, stage 6 of 6. Coming soon. Founder thinks it's still ugly.](badges/production.svg) | `production` |

## Usage

Paste this under the title of a README. When the status changes, change the name in the link and the text in the brackets.

```md
[![Status: Planning](https://raw.githubusercontent.com/hellopokkilee-dotcom/status-badges/main/badges/planning.svg)](https://github.com/hellopokkilee-dotcom/status-badges)
```

For anything actually live or work-related, use the plain badge (stage name only): `badges/plain/` instead of `badges/`.

![Status: Production, stage 6 of 6](badges/plain/production.svg)

This repo has to stay public, or the badges stop loading in other repos.

## Change the wording or the look

Edit `statuses.json` (wording) or the settings at the top of `build.py` (sizes, colours), then:

```
pip install -r requirements.txt
python build.py
```

Repos that use a badge usually pick up the new version within a few minutes. If you rename a stage, delete its old file in `badges/`.

Code and badges: MIT. Fonts: Gelasio and DM Sans, SIL Open Font License 1.1 (see `fonts/`).
