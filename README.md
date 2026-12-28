# GitHub Contributions Status

See your GitHub contributions in the Omarchy bar. The three numbers run from **two days ago** to **yesterday** to **today**. Click for a rolling 30-day calendar and total. Use **Refresh** in the calendar or right-click the bar widget to update the counts.

![Omarchy widget showing 5, 12 and 7 contributions above a 30-day calendar with a total of 128](preview.png)

*Sample data. Each cell shows the date above the count. The outline marks today.*

## Install

You need Omarchy with its Quickshell plugin system, Git, Python 3.10+, GNU `timeout` and GitHub CLI (`gh`). On Arch, the command-line packages are available via `sudo pacman -S --needed git python coreutils github-cli`.

If you haven't signed in to GitHub CLI yet, run `gh auth login --hostname github.com`. Review the code before installing. Omarchy runs plugins with your user permissions.

```sh
omarchy plugin add https://github.com/andrei141592/github-contributions-status.git --enable --yes
```

Check dependencies and local credential availability without printing the token:

```sh
python3 ~/.config/omarchy/plugins/andrei.github-contributions/doctor.py
```

## Privacy and refresh

The widget uses the active GitHub.com account in `gh`. It reads daily counts from GitHub's GraphQL API on startup and every 10 minutes. The range ends on your local date. Counts follow GitHub's contribution calendar and account permissions. Anyone who can see your screen can see those numbers.

The widget keeps results in memory and writes no credentials or history to disk. An exclamation mark means refresh failed. Click for details or right-click to retry.

```sh
# Turn off background requests, inspect the setting, then restore the default.
omarchy bar set andrei.github-contributions autoRefresh false --json
omarchy bar get andrei.github-contributions autoRefresh
omarchy bar set andrei.github-contributions autoRefresh true --json
```

With automatic refresh off, opening an empty calendar still fetches data.

## Update or remove

For installations managed by Omarchy, check the plugin directory for local edits first. Removal deletes the installed clone. To hide it temporarily, use `omarchy plugin disable andrei.github-contributions`.

```sh
omarchy plugin update andrei.github-contributions
```

If the old calendar still appears after updating, run `omarchy restart shell` to reload the widget.

```sh
omarchy plugin remove andrei.github-contributions
```

## Develop locally

From the repository root, run `python3 -m unittest -v` (offline, synthetic data) and `omarchy plugin validate .` (requires Omarchy). No pip dependencies are needed.

For a **development checkout only**, skip the standard install. Run `python3 link.py install`, then `omarchy bar put andrei.github-contributions --section centerEnd`. This links the current checkout directly into the shell. Keep it in place. To undo:

```sh
python3 link.py check && omarchy plugin disable andrei.github-contributions && python3 link.py remove
```

If verification fails, inspect the plugin link and the receipt in `~/.local/state/andrei.github-contributions.link.json` before making changes. The script respects XDG config and state paths and refuses to replace existing files.

[Romanian development guide](docs/README.ro.md) · [MIT license](LICENSE)
