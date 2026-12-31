# Profile maintenance

Run commands from the repository root with Python 3.11+.

- `uv run scripts/preview.py` renders both Markdown pages under `.preview/`. Open the printed file URL. External images require internet access.
- `python3 scripts/update_profile.py --offline` rebuilds from the saved public snapshot and embedded avatars.
- `python3 scripts/update_profile.py` refreshes through the authenticated GitHub CLI. It never commits or pushes.
- `python3 -m unittest discover -s tests` checks the snapshot, generated output and failure handling.

The GitHub workflow runs at 00:00 UTC (07:00 Jakarta) or manually on the default branch. It commits changed output after tests pass. Branch protection must allow the workflow to push. A falling PR count stops the refresh for review. Check for removed or newly private repositories before updating the baseline. Delete the local wall before an online rebuild to refresh cached avatars.

Edit the profile outside generated markers. Configure project labels and colors in `config/featured.json`, archive groups by owner in `config/categories.json`, and verified awards in `config/recognition.json`. Check award evidence manually before adding a badge. The wall counts distinct owners, including individuals. GitHub Stats, Top Languages and Streak are external cards maintained directly in the README.

## Recognition review, 2026-12-31

Screened 87 public project READMEs, 67 available contribution guides and up to 100 recent issue/PR titles per repository for contributor programs, badges, Hacktoberfest and Holopin. This covers public project material only. Older discussions and private community awards may be missing.

- Flisk lists seat 37 in [the founding roster](https://github.com/flisk-sh/flisk-cli/issues/60). The [Hall of Fame comment](https://github.com/flisk-sh/flisk-cli/pull/663#issuecomment-7681251143) records the first PR. Its count is historical.
- The Hacktoberfest reference in [Javascript-Projects](https://github.com/kokonior/Javascript-Projects) describes an event. It does not verify an individual award.
- Holopin remains linked to the public board. Project PR counts come from the public GitHub search snapshot.
