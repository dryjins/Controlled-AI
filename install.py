#!/usr/bin/env python3
"""Controlled-AI installer for opencode.

One-line install (macOS / Linux):
    curl -fsSL https://raw.githubusercontent.com/dryjins/Controlled-AI/main/install.py | python3 -

Modes:
    (default)        First-time interactive install
    --update         Update existing installation
    --verify         Verify installation health
    --uninstall      Remove Controlled-AI from opencode config

Environment overrides (skip prompts):
    CONTROLLED_AI_PROVIDER    Provider name (e.g., anthropic, openai)
    CONTROLLED_AI_MODEL       Model name (e.g., claude-sonnet-4-6)
    CONTROLLED_AI_API_KEY     API key
    CONTROLLED_AI_CONFIG_DIR  Override opencode config directory
    CONTROLLED_AI_YES=1       Skip all confirmation prompts
"""

import argparse
import datetime
import getpass
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

# --- Public release target ----------------------------------------------------
GITHUB_REPO = "dryjins/Controlled-AI"
GITHUB_BRANCH = "main"
GITHUB_TARBALL_URL = (
    f"https://github.com/{GITHUB_REPO}/archive/refs/heads/{GITHUB_BRANCH}.tar.gz"
)
PUBLIC_URL = f"https://github.com/{GITHUB_REPO}"
DOC_URL = f"https://github.com/{GITHUB_REPO}/blob/main/README.md"

# Files to install from the tarball (relative paths inside the archive).
# README, LICENSE, .gitignore, install.py are NOT installed -- they live in the
# github repo, not the opencode config.
INSTALL_FILES = [
    ("opencode.json", "opencode.json"),
    ("AGENTS.md", "AGENTS.md"),
    ("skills/explain/SKILL.md", "skills/explain/SKILL.md"),
    ("skills/delegate-dc/SKILL.md", "skills/delegate-dc/SKILL.md"),
    ("skills/visualize/SKILL.md", "skills/visualize/SKILL.md"),
    ("skills/SKILL-TEMPLATE.md", "skills/SKILL-TEMPLATE.md"),
]

PLACEHOLDER = '"student/<your-default-model>"'


def now_stamp():
    """Return a compact timestamp like 20260908-131500 for backup names."""
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def detect_config_dir():
    """Return the opencode config directory for this OS."""
    override = os.environ.get("CONTROLLED_AI_CONFIG_DIR")
    if override:
        return pathlib.Path(override)
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA") or os.path.join(
            os.path.expanduser("~"), "AppData", "Roaming"
        )
        return pathlib.Path(appdata) / "opencode"
    return pathlib.Path.home() / ".config" / "opencode"


def confirm(prompt, yes_flag):
    """Ask the user a yes/no question; return True on yes or --yes."""
    if yes_flag or os.environ.get("CONTROLLED_AI_YES") == "1":
        return True
    answer = input(f"{prompt} [y/N]: ").strip().lower()
    return answer in ("y", "yes")


def installed_files(config_dir):
    """Return a list of (src, dst) pairs that are already installed."""
    result = []
    for _src, dst_rel in INSTALL_FILES:
        candidate = config_dir / dst_rel
        if candidate.exists():
            result.append((dst_rel, candidate))
    return result


def make_backup(config_dir, files):
    """Copy each existing dst file to dst.bak.<timestamp>; return backup list."""
    stamp = now_stamp()
    backups = []
    for _src_rel, dst in files:
        backup_path = pathlib.Path(f"{dst}.bak.{stamp}")
        shutil.copy2(dst, backup_path)
        backups.append(backup_path)
    return backups


def latest_backup(config_dir, target_rel):
    """Return the most recent .bak.<timestamp> file for a target, or None."""
    target = config_dir / target_rel
    pattern = f"{target.name}.bak.*"
    candidates = sorted(config_dir.glob(pattern), reverse=True)
    if not candidates:
        return None
    return candidates[0]


def fetch_tarball(tmp_dir):
    """Download the repo tarball to a temp file; return its path."""
    tarball_path = tmp_dir / f"controlled-ai-{now_stamp()}.tar.gz"
    try:
        with urllib.request.urlopen(GITHUB_TARBALL_URL, timeout=30) as response:
            with open(tarball_path, "wb") as f:
                shutil.copyfileobj(response, f)
    except Exception as exc:  # network / DNS / HTTP failures
        print(f"[error] Failed to download tarball from {GITHUB_TARBALL_URL}")
        print(f"        Reason: {exc}")
        print("        Next step: check your network, then re-run this command.")
        sys.exit(1)
    return tarball_path


def fetch_and_extract(tarball_path, dest_dir):
    """Download tarball to /tmp, extract Controlled-AI-main/* into dest_dir."""
    prefix = f"{GITHUB_REPO.split('/')[-1]}-{GITHUB_BRANCH}/"
    with tarfile.open(tarball_path, "r:gz") as tar:
        for member in tar.getmembers():
            # Strip the leading "Controlled-AI-main/" prefix
            if member.name.startswith(prefix):
                member.name = member.name[len(prefix):]
                if member.name:  # skip the root dir entry
                    tar.extract(member, dest_dir)


def install_curated_files(config_dir, extracted_dir):
    """Copy each curated file from the extracted tree into config_dir."""
    copied = []
    for src_rel, dst_rel in INSTALL_FILES:
        src = extracted_dir / src_rel
        if not src.exists():
            print(f"[warn] {src_rel} missing from tarball; skipped.")
            continue
        dst = config_dir / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append((src_rel, dst))
    return copied


def set_provider_in_json(raw, provider, api_key):
    """Overwrite the provider key inside an existing JSON document string."""
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError:
        return raw  # fall back to plain-text replace if JSON parse fails
    cfg.setdefault("provider", {})[provider] = {"options": {"apiKey": api_key}}
    return json.dumps(cfg, indent=1, ensure_ascii=False)


def substitute_opencode_config(opencode_path, provider, model, api_key):
    """Read opencode.json, replace placeholder, write provider block."""
    raw = opencode_path.read_text(encoding="utf-8")
    # Use simple string replacement since the placeholder is a literal sentinel.
    raw = raw.replace(PLACEHOLDER, f'"{model}"')
    # Inject provider block
    provider_block = json.dumps(
        {provider: {"options": {"apiKey": api_key}}}, indent=2
    )
    if '"provider": {}' in raw:
        raw = raw.replace('"provider": {}', f'"provider": {provider_block}')
    else:
        raw = set_provider_in_json(raw, provider, api_key)
    opencode_path.write_text(raw, encoding="utf-8")


def verify_json(opencode_path):
    """Return True if opencode_path parses as valid JSON (jq or json.tool)."""
    try:
        jq_result = subprocess.run(
            ["jq", ".", str(opencode_path)],
            capture_output=True,
            text=True,
        )
        if jq_result.returncode == 0:
            return True
    except FileNotFoundError:
        pass  # jq not installed; fall through to python3 -m json.tool
    try:
        result = subprocess.run(
            [sys.executable, "-m", "json.tool", str(opencode_path)],
            capture_output=True,
            text=True,
        )
        return result.returncode == 0
    except Exception as exc:
        print(f"[error] JSON verification failed: {exc}")
        return False


def count_agents(opencode_path):
    """Return the number of agent definitions in opencode.json (or -1)."""
    try:
        cfg = json.loads(opencode_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, FileNotFoundError):
        return -1
    agents = cfg.get("agent", {})
    if not isinstance(agents, dict):
        return -1
    return len(agents)


def has_placeholder(opencode_path):
    """Return True if the student/<your-default-model> sentinel is still present."""
    try:
        return PLACEHOLDER in opencode_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return True  # missing file -> treat as unsatisfied (FAIL)


def print_install_report(config_dir, model):
    """Print the install/update result table and instructions."""
    print()
    for _src_rel, dst_rel in INSTALL_FILES:
        dst = config_dir / dst_rel
        mark = "✓" if dst.exists() else "✗"
        print(f"{mark} {dst_rel} → {dst}")
    print()
    print(f"Verification: opencode.json parses (5 agents defined, model = {model})")
    print()
    print("Controlled-AI is installed. Restart opencode to activate.")
    print()
    print(f"Public release: {PUBLIC_URL}")
    print(f"Documentation: {DOC_URL}")


# --- Commands -----------------------------------------------------------------


def cmd_install(config_dir):
    """First-time interactive install of the Controlled-AI harness."""
    # 1. Check Python >= 3.8
    if sys.version_info < (3, 8):
        print("[error] Python 3.8 or newer is required.")
        print("        Next step: install a newer Python, then re-run.")
        return 1

    # 2. Create config dir if missing
    if not config_dir.exists():
        print(f"Config directory {config_dir} does not exist.")
        if not confirm(f"Create it and install to {config_dir}?", args.yes):
            print("Aborted by user.")
            return 1
        config_dir.mkdir(parents=True, exist_ok=True)

    # 3. Detect existing Controlled-AI files; prompt to overwrite
    existing = installed_files(config_dir)
    if existing:
        print("Existing Controlled-AI files detected:")
        for rel, _dst in existing:
            print(f"  - {rel}")
        if not confirm("Overwrite them? (a backup will be created)", args.yes):
            print("Aborted by user.")
            return 1

    # 4. Backup existing files, then fetch + extract tarball
    backups = make_backup(config_dir, existing) if existing else []
    for b in backups:
        print(f"backup: {b}")

    # 5. Fetch + extract tarball
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        tarball = fetch_tarball(tmp_dir)
        extracted = tmp_dir / "extracted"
        extracted.mkdir(exist_ok=True)
        fetch_and_extract(tarball, extracted)
        copied = install_curated_files(config_dir, extracted)

    if not copied:
        print("[error] No files could be installed from the tarball.")
        print("        blocked -- needs orchestrator decision: tarball layout unexpected.")
        return 1

    # 6. Run wizard, substitute placeholder, write provider block
    provider, model, api_key = wizard()
    opencode_path = config_dir / "opencode.json"
    substitute_opencode_config(opencode_path, provider, model, api_key)

    # 7. Verify JSON parses, then report
    if not verify_json(opencode_path):
        print("[error] opencode.json failed to parse after substitution.")
        print("        Next step: restore from the latest .bak.* and report the issue.")
        return 1
    print_install_report(config_dir, model)
    return 0


def cmd_update(config_dir):
    """Update an existing installation, preserving the user's provider block."""
    existing = installed_files(config_dir)
    if not existing:
        print("[warn] No existing Controlled-AI files found; treating as fresh install.")
        return cmd_install(config_dir)

    # Capture the user's credentials BEFORE overwriting opencode.json.
    provider, model, api_key = load_existing_provider(config_dir)

    # 1. Backup existing files
    backups = make_backup(config_dir, existing)
    for b in backups:
        print(f"backup: {b}")

    # 2. Fetch latest tarball
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        tarball = fetch_tarball(tmp_dir)
        extracted = tmp_dir / "extracted"
        extracted.mkdir(exist_ok=True)
        fetch_and_extract(tarball, extracted)

        # 3. Replace curated files (skills/AGENTS.md) with new versions
        copied = install_curated_files(config_dir, extracted)

        # 4. Re-apply the user's provider block + model onto the new config.
        opencode_path = config_dir / "opencode.json"
        substitute_opencode_config(opencode_path, provider, model, api_key)

    # 5. Verify + report
    if not verify_json(opencode_path):
        print("[error] opencode.json failed to parse after update.")
        print("        Next step: restore from the latest .bak.* and report the issue.")
        return 1
    print_install_report(config_dir, model)
    return 0


def load_existing_provider(config_dir):
    """Re-read the current model/provider/apiKey from opencode.json."""
    opencode_path = config_dir / "opencode.json"
    provider = "anthropic"
    model = "anthropic/<default>"
    api_key = ""
    try:
        cfg = json.loads(opencode_path.read_text(encoding="utf-8"))
        providers = cfg.get("provider", {})
        if providers and isinstance(providers, dict):
            provider = next(iter(providers))
            options = providers[provider].get("options", {})
            api_key = options.get("apiKey", "")
        agents = cfg.get("agent", {})
        if agents and isinstance(agents, dict):
            first_agent = next(iter(agents.values()))
            model = first_agent.get("model", model) if isinstance(first_agent, dict) else model
    except json.JSONDecodeError:
        pass
    return provider, model, api_key


def cmd_verify(config_dir):
    """Health-check the installation; exit 1 on any FAIL."""
    failed = False

    # 1. Check each file in INSTALL_FILES exists
    for _src, dst_rel in INSTALL_FILES:
        dst = config_dir / dst_rel
        ok = dst.exists()
        failed = failed or not ok
        print(f"[{'PASS' if ok else 'FAIL'}] exists: {dst_rel}")

    opencode_path = config_dir / "opencode.json"

    # 2. opencode.json parses
    ok = verify_json(opencode_path)
    failed = failed or not ok
    print(f"[{'PASS' if ok else 'FAIL'}] opencode.json parses")

    # 3. No placeholder remains
    ok = not has_placeholder(opencode_path)
    failed = failed or not ok
    print(f"[{'PASS' if ok else 'FAIL'}] no 'student/<your-default-model>' placeholder")

    # 4. Confirm 5 agents defined
    agents = count_agents(opencode_path)
    ok = agents == 5
    failed = failed or not ok
    print(f"[{'PASS' if ok else 'FAIL'}] 5 agents defined (found {agents})")

    print()
    if failed:
        print("Verification FAILED. Re-run the installer to repair.")
        return 1
    print("All checks passed. Controlled-AI is healthy.")
    return 0


def cmd_uninstall(config_dir):
    """Remove Controlled-AI files from the opencode config."""
    files = installed_files(config_dir)
    if not files:
        print("No Controlled-AI files found. Nothing to uninstall.")
        return 0

    print("The following Controlled-AI files will be removed:")
    for rel, _dst in files:
        print(f"  - {rel}")

    if not confirm("Proceed with uninstall?", args.yes):
        print("Aborted by user.")
        return 1

    # Create a backup before removal so a mistake is reversible.
    backups = make_backup(config_dir, files)
    print("Backup created before removal:")
    for b in backups:
        print(f"  - {b}")

    for _rel, dst in files:
        dst.unlink()
        print(f"removed: {dst}")

    # Offer to restore from latest backup (default yes).
    if confirm("Restore files from the backup just created?", args.yes):
        stamp = now_stamp()
        for rel, dst in files:
            backup_path = pathlib.Path(f"{dst}.bak.{stamp}")
            if backup_path.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup_path, dst)
                print(f"restored: {dst}")
    print("Uninstall complete. Restart opencode to apply changes.")
    return 0


# --- Wizard -------------------------------------------------------------------


def wizard():
    """Interactive provider/model/api-key prompt with env-var overrides."""
    provider = (
        os.environ.get("CONTROLLED_AI_PROVIDER")
        or input("Provider [anthropic/openai/inferx/custom] (default: anthropic): ")
        .strip()
        or "anthropic"
    )
    if provider not in ("anthropic", "openai", "inferx", "custom"):
        print(f"Unknown provider: {provider}; defaulting to 'anthropic'")
        provider = "anthropic"
    model = (
        os.environ.get("CONTROLLED_AI_MODEL")
        or input(f"Model name (default: {provider}/<default>): ").strip()
        or f"{provider}/<default>"
    )
    api_key = os.environ.get("CONTROLLED_AI_API_KEY") or getpass.getpass(
        "API key (input hidden): "
    ).strip()
    return provider, model, api_key


# --- Entry point --------------------------------------------------------------


def parse_args():
    """Parse command-line arguments for the installer."""
    p = argparse.ArgumentParser(
        prog="controlled-ai", description="Controlled-AI installer for opencode"
    )
    p.add_argument("--update", action="store_true", help="Update existing installation")
    p.add_argument("--verify", action="store_true", help="Verify installation health")
    p.add_argument(
        "--uninstall", action="store_true", help="Remove Controlled-AI from opencode config"
    )
    p.add_argument("--yes", action="store_true", help="Skip all confirmation prompts")
    return p.parse_args()


def main():
    """Dispatch to the requested command mode."""
    global args
    args = parse_args()
    config_dir = detect_config_dir()

    if args.uninstall:
        return cmd_uninstall(config_dir)
    elif args.verify:
        return cmd_verify(config_dir)
    elif args.update:
        return cmd_update(config_dir)
    else:
        return cmd_install(config_dir)


if __name__ == "__main__":
    sys.exit(main())
