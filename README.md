# ProjectX - Streak Tracker

Started: 2026-12-01
Current streak: Day 28

This repository maintains your daily streak through automatic commits made when you open your laptop.

- Day 1 streak! ✨

- Day 2 streak! 🔥

- Day 3 streak! 💪

- Day 4 streak! 

- Day 5 streak! 

- Day 6 streak! 

- Day 7 streak! 🎉

- Day 8 streak! 

- Day 9 streak! 

- Day 10 streak! 

- Day 11 streak! 

- Day 12 streak! 

- Day 13 streak! 

- Day 14 streak! 🚀

- Day 15 streak! 

- Day 16 streak! 

- Day 17 streak! 

- Day 18 streak! 

- Day 19 streak! 

- Day 20 streak! 

- Day 21 streak! 🌟

- Day 22 streak! 

- Day 23 streak! 

- Day 24 streak! 

- Day 25 streak! 

- Day 26 streak! 

- Day 27 streak! 

- Day 28 streak! 

## How It Works

✅ Open your laptop → Agent runs automatically
✅ Checks if commit needed for today
✅ Commits streak milestone using GitHub CLI
✅ Syncs to GitHub securely
✅ Never miss a day with local memory tracking

## GitHub CLI Setup

### Prerequisites
- **GitHub CLI** installed and logged in
- Python 3.x

### Installation (if not installed)
```bash
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg
echo 'deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main' | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update
sudo apt install gh
```

### Authentication
```bash
gh auth login
```
*(You can choose HTTPS, click "Already have an auth token", paste your GitHub Personal Access Token)*

### Access Token (Optional)
If needed for GitHub CLI, create one: https://github.com/settings/tokens
- Select `repo` scope
- Generate and copy the token

## Run the Agent

Simply run:
```bash
python3 streak_agent.py
```

Or make it executable:
```bash
chmod +x streak_agent.py
./streak_agent.py
```

## How It Works Under the Hood

### 1️⃣ Authentication Detection
- Checks if GitHub CLI is installed
- Verifies authentication status
- Uses secure system authentication (no hardcoded tokens)

### 2️⃣ Streak Tracking
- Tracks commits in `streak_tracker.txt` (local file)
- Stores: `last_commit_date|current_streak_day|already_committed`
- Prevents duplicate commits for the same day

### 3️⃣ README Updates
- Automatically adds streak milestones to README
- Uses emojis for milestones:
  - ✨ Day 1
  - 🔥 Day 2
  - 💪 Day 3
  - 🎉 Day 7
  - 🚀 Day 14
  - 🌟 Day 21
  - 🏆 Day 30
  - 👑 Day 50
  - 💯 Day 100

### 4️⃣ GitHub Sync
- Uses `gh repo sync` for secure operation
- Falls back to `git push` if needed
- No credentials stored in code (uses system authentication)

## Commit Schedule

- **Trigger**: Auto-starts when you open your laptop
- **Check**: Reads local tracking file for today's status
- **Action**: Commits today's streak milestone
- **Sync**: Sends to GitHub using GitHub CLI

## Troubleshooting

### "GitHub CLI not authenticated"
```bash
gh auth login
gh auth status
```

### Sync fails
```bash
cd projectx/
git push origin main
```

### Need to reauthenticate
```bash
gh auth logout
gh auth login
```

## Security Features

🔒 **No hardcoded credentials** - Uses system's GitHub CLI
🔒 **No tokens in source code**
🔒 **Local-only tracking** - Streak data stored locally
🔒 **Minimal data collection** - Only commits and README updates

## No Cloud Costs

This agent runs locally on your laptop with zero cloud costs or AI tokens needed.

## Credits

Built with GitHub CLI for secure authentication 🚀