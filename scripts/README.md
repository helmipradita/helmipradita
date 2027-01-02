# Profile maintenance

Run commands from the repository root with Python 3.11+.

- `uv run scripts/preview.py` renders both Markdown pages under `.preview/`. Open the printed file URL. External images require internet access.
- `python3 scripts/update_profile.py --offline` rebuilds from the saved public snapshot and embedded avatars.
- `python3 scripts/update_profile.py` refreshes through the authenticated GitHub CLI. It never commits or pushes.
- `python3 -m unittest discover -s tests` checks the snapshot, generated output and failure handling.

The GitHub workflow runs at 00:00 UTC (07:00 Jakarta) or manually on the default branch. It commits changed output after tests pass. Branch protection must allow the workflow to push. A falling PR count stops the refresh for review. Check for removed or newly private repositories before updating the baseline. Delete the local wall before an online rebuild to refresh cached avatars.

Edit the profile outside generated markers. Configure archive groups by owner in `config/categories.json`, verified awards in `config/recognition.json`, and repositories to hide in `config/excluded.json`. Check award evidence manually before adding a badge. The wall counts distinct owners, including individuals. GitHub Stats, Top Languages and Streak are external cards maintained directly in the README.

## Badge artwork

Edit `config/badges.json` to change both badge groups. Each brand defines its icon key, background color and label width in pixels. The stack lists brands by category. Organizations map GitHub logins to brand names and appear in descending PR count, with ties in configuration order.

The generator renders both groups offline. It writes the same 20px label to `assets/stack/` and adds a dark count segment for `assets/badges/`. Run `python3 scripts/update_profile.py --offline` after editing the configuration. GitHub avatars are only used in the project owner wall.

The white SVG paths in `config/icons.json` use a 24 × 24 viewBox. Standard paths come from [Simple Icons](https://github.com/simple-icons/simple-icons) via [Shields.io](https://shields.io/docs/logos). GoFiber uses the Go icon. The small Flisk, Floci, Pest and Ping.gg symbols are custom approximations based on the public organization avatars. The Pest symbol uses a stylized P for readability at 14px.

The three stack groups follow [the portfolio](https://helmipradita.dev/tech-stack). Additional glyphs come from Simple Icons 16.42.0 and the portfolio’s AWS, Loki, Tempo and BullMQ artwork. The REST API and WebSocket badges use custom symbols. See the [Devicon license](../assets/stack/LICENSE.txt).

## Recognition review, 2026-12-31

Screened 87 public project READMEs, 67 available contribution guides and up to 100 recent issue/PR titles per repository for contributor programs, badges, Hacktoberfest and Holopin. This covers public project material only. Older discussions and private community awards may be missing.

- Flisk lists seat 37 in [the founding roster](https://github.com/flisk-sh/flisk-cli/issues/60). The [Hall of Fame comment](https://github.com/flisk-sh/flisk-cli/pull/663#issuecomment-7681251143) records the first PR. Its count is historical.
- Holopin remains linked to the public board. Organization badges count merged PRs across the featured organization’s public repositories after exclusions. The archive keeps per-repository counts and the annual overview. Mark older awards with `"historical": true` to move them into the expandable section.
