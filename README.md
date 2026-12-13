# Personal dotfiles

## Set up Codex on another machine

Clone this repository to a permanent location. Run the commands below from its root. The links use absolute paths so later updates to the checkout also update the installed files.

```sh
mkdir -p "$HOME/.codex/hooks" "$HOME/.agents/skills/sdd-spec"
ln -s "$PWD/.codex/AGENTS.md" "$HOME/.codex/AGENTS.md"
ln -s "$PWD/.agents/skills/sdd-spec/SKILL.md" "$HOME/.agents/skills/sdd-spec/SKILL.md"
ln -s "$PWD/.codex/hooks/permission_request.py" "$HOME/.codex/hooks/permission_request.py"
```

On an existing installation, keep any links that already point to this checkout. Merge the guidance into your existing files where you have local customizations.

Review [.codex/config.toml](.codex/config.toml) before adopting its settings. It contains this machine's trusted project paths and model preference. To enable the shell approval hook, copy the `hooks.PermissionRequest` configuration into your Codex config, confirm that its Python interpreter exists, and review the hook when Codex prompts for trust. To use the optional spec-workflow MCP server, also copy its `mcp_servers.spec-workflow` section. Start a new Codex session to load the personal instructions. See the [workflow guide](.agents/CODEX_WORKFLOWS.md) for usage.

## Enable personal Git pre-commit checks

Use a Git version with configured hook support and install Gitleaks on the PATH used by your Git client. This setup was tested with Git 2.54.0 and Gitleaks 8.30.1. On macOS with Homebrew:

```sh
brew install gitleaks
gitleaks version
git help --config | grep -F 'hook.<friendly-name>.event'
```

From the checkout, run `git hook list pre-commit`. If it lists `personal-staged-checks`, the checks are already enabled. Otherwise, choose one of the following:

- **Use the shared Git configuration** (including aliases and difftastic settings). Include it once from your existing config. This keeps the hook in sync with the checkout.

  ```sh
  git config --global --add include.path "$PWD/.gitconfig_shared"
  ```

- **Use only the pre-commit checks.** Copy the named hook into your global config. Run these commands again after the shared hook changes.

  ```sh
  git config --global hook.personal-staged-checks.event pre-commit
  git config --global hook.personal-staged-checks.command \
    "$(git config --file .gitconfig_shared --get hook.personal-staged-checks.command)"
  ```

Gitleaks scans the staged diff for credentials and redacts detected values. Git then checks the staged diff for whitespace errors and conflict markers. A finding or a missing scanner stops the commit. Repository-specific pre-commit hooks also run.

To verify the setup without creating a commit, use a disposable repository:

```sh
check_repo=$(mktemp -d)
git -C "$check_repo" init -q
git -C "$check_repo" hook list pre-commit
printf 'sample with trailing space \n' > "$check_repo/sample.txt"
git -C "$check_repo" add sample.txt
git -C "$check_repo" hook run pre-commit
```

The list should contain `personal-staged-checks`, and the last command should report trailing whitespace and exit with a failure.
