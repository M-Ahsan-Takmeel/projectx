#!/usr/bin/env python3
"""
Smart Streak Commit Agent for ProjectX
Automatically maintains GitHub streak when you open your laptop using GitHub CLI
"""

import os
import re
import time
import subprocess
import json
from datetime import datetime

# Configuration
# Resolve paths from this script's own location so the repo can be moved
# without breaking the agent.
REPO_DIR = os.path.dirname(os.path.abspath(__file__))
GITHUB_USER = "M-Ahsan-Takmeel"  # Your GitHub username
GITHUB_REPO = "projectx"  # Your GitHub repository name
GITHUB_EMAIL = "ahsantakmeel516@gmail.com"  # Your GitHub email from git config

# Streak tracking file
TRACKER_FILE = os.path.join(REPO_DIR, "streak_tracker.txt")
README_FILE = os.path.join(REPO_DIR, "README.md")

def run_command(command, check=True, cwd=None):
    """Run a shell command and return output"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            check=check,
            cwd=cwd
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {command}")
        print(f"Error: {e.stderr}")
        return None, e.stderr, e.returncode

def check_gh_cli_installed():
    """Check if GitHub CLI is installed and available"""
    stdout, stderr, returncode = run_command("gh --version")
    if returncode != 0 or not stdout:
        return False
    return True

def verify_github_cli_auth():
    """Check if gh CLI is authenticated"""
    stdout, stderr, returncode = run_command("gh auth status")
    if returncode != 0:
        print("❌ GitHub CLI not authenticated")
        print("💡 Run: gh auth login")
        return False

    # Parse auth status - check for successful authentication indicators
    if "Logged in as" in stdout or "✓" in stdout:
        # Extract username from output
        if "Logged in as" in stdout:
            username = stdout.split("Logged in as")[1].split()[0]
            print(f"✅ GitHub CLI authenticated as: {username}")
            return True
        elif "M-Ahsan-Takmeel" in stdout:
            print(f"✅ GitHub CLI authenticated as: M-Ahsan-Takmeel")
            return True

    print("❌ GitHub CLI auth status is unclear")
    print(f"Status output: {stdout}")
    return False

def verify_repository_cloned():
    """Check if the repository is properly cloned with gh"""
    stdout, stderr, returncode = run_command(
        f"gh repo view {GITHUB_USER}/{GITHUB_REPO} --json name",
        cwd=REPO_DIR
    )

    if returncode != 0 or "Not found" in stdout:
        print(f"❌ Repository not found: {GITHUB_USER}/{GITHUB_REPO}")
        print("💡 Run: gh repo clone")
        return False

    print(f"✅ Repository verified: {stdout}")
    return True

def get_current_streak():
    """Return the NEXT streak day number.

    Reads the "Current streak: Day N" line from the README and returns N + 1.
    Falls back to the highest "Day N" found, else 1.
    """
    try:
        with open(README_FILE, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        return 1

    match = re.search(r'Current streak:\s*Day\s*(\d+)', content)
    if match:
        return int(match.group(1)) + 1

    days = [int(d) for d in re.findall(r'Day\s+(\d+)', content)]
    return (max(days) + 1) if days else 1

def is_today_committed():
    """Check if today has already been committed.

    Tracker format: <date>|<day label>|<true|false>
    Today only counts as committed when the date matches AND the flag is true.
    Older two-field files fall back to date-only matching.
    """
    try:
        with open(TRACKER_FILE, 'r') as f:
            content = f.read().strip()
        parts = content.split('|')
        if not parts or parts[0] != datetime.now().strftime('%Y-%m-%d'):
            return False
        if len(parts) >= 3:
            return parts[2].strip().lower() == 'true'
        return True  # legacy file: matching date means committed
    except FileNotFoundError:
        return False

def update_tracker(streak_day):
    """Update the tracking file with today's date and streak"""
    today = datetime.now().strftime('%Y-%m-%d')
    with open(TRACKER_FILE, 'w') as f:
        f.write(f"{today}|Day {streak_day}|true")

def update_readme(streak_day):
    """Update README with today's streak milestone"""
    today = datetime.now().strftime('%Y-%m-%d')
    milestone = f"- Day {streak_day} streak! "

    try:
        with open(README_FILE, 'r') as f:
            content = f.read()

        if streak_day == get_current_streak() and f"- Day {streak_day} streak!" in content:
            print(f"Day {streak_day} milestone already exists in README")
            return

        new_content = content.replace(f"Current streak: Day {streak_day - 1}", f"Current streak: Day {streak_day}")

        milestone_line = milestone + emoji(streak_day) + "\n"

        sections = new_content.split('\n')
        insert_index = len(sections)
        for i, line in enumerate(sections):
            if 'No Cloud Costs' in line or '##' in line:
                insert_index = i
                break

        sections.insert(insert_index, milestone_line)
        new_content = '\n'.join(sections)

        with open(README_FILE, 'w') as f:
            f.write(new_content)

        print(f"Updated README to Day {streak_day}")
    except Exception as e:
        print(f"Error updating README: {e}")

def emoji(day):
    """Get emoji based on streak day"""
    emojis = {
        1: '✨',
        2: '🔥',
        3: '💪',
        7: '🎉',
        14: '🚀',
        21: '🌟',
        30: '🏆',
        50: '👑',
        100: '💯'
    }
    return emojis.get(day, '')

def sync_with_github():
    """Sync changes to GitHub using GitHub CLI"""
    print("🚀 Syncing with GitHub using GitHub CLI...")

    stdout, stderr, returncode = run_command("gh auth status")
    if returncode != 0:
        print("❌ GitHub CLI authentication failed")
        print("💡 Run: gh auth login and then try again")
        return False

    print(f"✅ GitHub CLI authenticated (account: {GITHUB_USER})")

    # Determine the current branch (your repo uses master, not main)
    branch, _, rc = run_command("git rev-parse --abbrev-ref HEAD", cwd=REPO_DIR)
    if rc != 0 or not branch:
        branch = "master"

    # `git push` uses the credential helper configured by `gh auth setup-git`,
    # so no token ever needs to appear in code or in a URL.
    stdout, stderr, returncode = run_command(
        f"git push origin {branch}",
        cwd=REPO_DIR,
        check=False
    )

    if returncode == 0:
        print(f"✅ Successfully pushed to GitHub (branch: {branch})!")
        return True

    # Some setups need the gh credential helper wired into git first.
    print("   Wiring git to GitHub CLI credentials and retrying...")
    run_command("gh auth setup-git", cwd=REPO_DIR, check=False)
    stdout, stderr, returncode = run_command(
        f"git push origin {branch}",
        cwd=REPO_DIR,
        check=False
    )
    if returncode == 0:
        print(f"✅ Successfully pushed to GitHub (branch: {branch})!")
        return True

    print("❌ Failed to push to GitHub")
    if stderr:
        print(f"   {stderr}")
    print(f"💡 Run 'git push origin {branch}' manually after authentication")
    return False

def check_and_commit_streak():
    """Main function to check and maintain streak"""
    print("⚡ Streak Agent Starting...")
    print("=" * 50)

    print("🔍 Checking GitHub CLI...")

    if not check_gh_cli_installed():
        print("❌ GitHub CLI not installed!")
        print("💡 Install with: curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg && echo 'deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main' | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null && sudo apt update && sudo apt install gh")
        return False

    print("✅ GitHub CLI is installed")

    if not verify_github_cli_auth():
        return False

    if not verify_repository_cloned():
        return False

    os.chdir(REPO_DIR)

    if not os.path.exists('.git'):
        print("Initializing git repository...")
        run_command("git init")
        run_command(f'git config user.name "{GITHUB_USER}"')
        run_command(f'git config user.email "{GITHUB_EMAIL}"')
        run_command("git add .")
        run_command("git commit -m 'Initial setup: ProjectX streak tracker'")
        print("✅ Git initialized and initial commit made")

    if is_today_committed():
        streak = get_current_streak() - 1
        print(f"✅ Already committed today. Current streak: Day {streak}")
        # Self-heal: if a previous push failed, the branch may be ahead of
        # the remote. Try to sync anyway so no commit is left stranded.
        ahead, _, rc = run_command(
            "git rev-list --count origin/$(git rev-parse --abbrev-ref HEAD)..HEAD 2>/dev/null || echo 0",
            cwd=REPO_DIR, check=False
        )
        if rc == 0 and ahead and ahead.strip() not in ("0", ""):
            print(f"📤 {ahead.strip()} local commit(s) not yet on GitHub. Pushing...")
            sync_with_github()
        print("⏹️ Agent exiting now...")
        return True

    print("📅 Today needs a commit!")

    current_streak = get_current_streak()

    update_readme(current_streak)
    update_tracker(current_streak)

    run_command("git add -A")
    commit_msg = f"Updated streak to Day {current_streak}"
    print(f"📤 Committing: {commit_msg} with emojis {emoji(current_streak)}")
    run_command(f'git commit -m "{commit_msg} {emoji(current_streak)}"')

    if not sync_with_github():
        print("⚠️ Sync failed, but local commit is complete!")
        print("💡 The agent will retry the push next time it runs.")

    print(f"🎉 Streak updated to Day {current_streak}!")
    print("=" * 50)
    return True

def main():
    """Main execution"""
    print("=" * 50)
    print("  ProjectX Streak Agent (GitHub CLI Version)")
    print("=" * 50)
    print(f"📍 Working directory: {REPO_DIR}")
    print(f"🕐 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"👤 GitHub: @{GITHUB_USER}")
    print(f"📦 Repo: {GITHUB_USER}/{GITHUB_REPO}")
    print()

    try:
        check_and_commit_streak()
    except Exception as e:
        print(f"❌ Error running agent: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    exit(main())