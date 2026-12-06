# base44-github-badges

Show your Base44 badges on your GitHub profile. One command, your profile URL in, a polished card out.

<div align="center">
<picture><source media="(prefers-color-scheme: dark)" srcset="examples/base44-badges-dark.svg"><source media="(prefers-color-scheme: light)" srcset="examples/base44-badges-light.svg"><img src="examples/base44-badges-dark.svg" alt="Example card: the Base44 badges of @indica" width="720"></picture>
</div>

## Use it

You need Python 3.8 or newer. Nothing to install.

```sh
curl -O https://raw.githubusercontent.com/indicaindependent/base44-github-badges/main/b44badges.py
python3 b44badges.py https://app.base44.com/@yourname
```

It asks two questions (theme, and badges per row), then writes:

- `base44-badges-dark.svg` and `base44-badges-light.svg` (or one `base44-badges.svg` if you pick a single theme)
- `README-snippet.md`, the markup to paste into your profile README

Copy the SVG files into your profile repository (the one named after your username) next to `README.md`,
paste the snippet where you want the card, and commit. With both themes, GitHub shows the one that matches
the reader's light or dark mode.

### Options

| Option | What it does |
|---|---|
| `--theme dark\|light\|both` | Card colours. `both` follows the reader's GitHub theme. |
| `--columns 2\|3\|4` | Badges per row. |
| `--milestones` | Adds a row with your profile milestones (Year One, streaks and so on). |
| `--name "Your Name"` | The name on the card, if you want something other than your Base44 display name. |
| `--no-dates` | Hides the "Earned" month under each badge. |
| `--out DIR` | Where to write the files. |

Pass the options and it asks nothing, which suits a scheduled job.

## How it works

It reads the same public data your Base44 profile page shows (`app.base44.com/@yourname`): display name,
tier, badges with their descriptions and dates, and milestones. No login, no token, nothing written anywhere
except the files in your folder. Every badge gets a line icon instead of an emoji; badges the tool doesn't
know yet get a neutral hexagon, so new Base44 badges still show up.

The card is a static file. When you earn a new badge, run the command again and commit the new SVGs.

## Notes

- Not affiliated with or endorsed by Base44. Badge names and descriptions come from your own profile.
- The profile data endpoint is the one Base44's own profile page uses. It is not a documented public API, so it
  could change. If the tool stops working, open an issue.

## License

MIT. See [LICENSE](LICENSE).
