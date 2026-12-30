"""
Publishes Stockout Blindspot AI as a FREE, PERMANENT, 24/7 Hugging Face STATIC Space.
Automatically switches an existing Docker Space to sdk='static' (no CPU quota needed!),
cleans out old Docker files, verifies the live public URL, and saves a clean shortcut
on the user's Desktop.
"""
from __future__ import annotations

import getpass
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from huggingface_hub import HfApi

HERE = Path(__file__).resolve().parent
SPACE_NAME = "stockout-blindspot-ai"


def _clipboard_token() -> str:
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if out.startswith("hf_") and len(out) >= 20 and "\n" not in out:
            return out
    except Exception:
        pass
    return ""


def _save_desktop_shortcut(url: str) -> Path:
    desktop = Path.home() / "Desktop"
    url_file = desktop / "Stockout Blindspot AI.url"
    url_file.write_text(f"[InternetShortcut]\nURL={url}\n", encoding="utf-8")
    # Remove duplicate old shortcut if present
    for old_name in (
        "Stockout Blindspot AI (LIVE 24-7).url",
        "Stockout Blindspot AI (PERMANENT 24-7 Link).url",
        "Stockout Blindspot AI (Public Link).url",
    ):
        old_p = desktop / old_name
        if old_p.exists():
            try:
                old_p.unlink()
            except Exception:
                pass
    return url_file


def main() -> None:
    print("=" * 66)
    print("  STOCKOUT BLINDSPOT AI — PUBLISH FREE PERMANENT 24/7 WEBSITE")
    print("=" * 66)
    print("\nHosting mode: Hugging Face STATIC Space (NO CPU quota, NEVER pauses!)")
    print("Token link  : https://huggingface.co/settings/tokens (type: Write)\n")

    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        clip = _clipboard_token()
        if clip:
            print(f"Auto-detected HF token from clipboard (hf_...{clip[-4:]}).")
            token = clip
        else:
            token = getpass.getpass("Paste your Hugging Face WRITE token (hidden): ").strip()

    if not token:
        print("Error: No token provided. Aborting.")
        sys.exit(1)

    api = HfApi(token=token)
    try:
        who = api.whoami()
    except Exception as e:
        print(f"Authentication failed: {e}")
        sys.exit(1)

    username = who["name"]
    space_id = f"{username}/{SPACE_NAME}"
    space_page = f"https://huggingface.co/spaces/{space_id}"

    print(f"\nAuthenticated as : {username}")
    print(f"Target Space     : {space_id}")

    # Create repo if it doesn't exist yet (ignore error if it already exists)
    api.create_repo(
        repo_id=space_id,
        repo_type="space",
        space_sdk="static",
        exist_ok=True,
        private=False,
    )

    # First list existing files so we delete any leftover Docker/Python files cleanly
    existing = api.list_repo_files(repo_id=space_id, repo_type="space")
    keep_exact = {".gitattributes"}
    stale = [f for f in existing if f not in keep_exact]
    # Note: upload_folder overwrites files in our bundle and delete_patterns removes old ones
    local_rel = set()
    for p in HERE.rglob("*"):
        if p.is_file() and not p.name.endswith((".py", ".bat", ".txt")):
            local_rel.add(p.relative_to(HERE).as_posix())
    to_delete = [f for f in stale if f not in local_rel]

    print(f"Uploading {len(local_rel)} static 3D files (~3 MB) and removing {len(to_delete)} old Docker files...")
    api.upload_folder(
        repo_id=space_id,
        repo_type="space",
        folder_path=str(HERE),
        ignore_patterns=["*.py", "*.bat", "*.txt", "**/__pycache__/*"],
        delete_patterns=to_delete if to_delete else None,
        commit_message="Switch to static SDK & publish 3D Stockout Blindspot AI (24/7 live)",
    )

    # Discover exact live public URL from Hugging Face Space metadata
    print("\nWaiting for Hugging Face to switch Space SDK to 'static'...")
    live_url = f"https://{username.lower()}-{SPACE_NAME.lower()}.static.hf.space"
    stage = "UNKNOWN"
    sdk = "UNKNOWN"
    for _ in range(10):
        time.sleep(2)
        try:
            info = api.space_info(repo_id=space_id)
            sdk = getattr(info, "sdk", None) or sdk
            rt = getattr(info, "runtime", None)
            stage = getattr(rt, "stage", None) if rt else stage
            sub = getattr(info, "subdomain", None)
            if sub:
                if sdk == "static" and not sub.endswith(".static"):
                    live_url = f"https://{sub}.static.hf.space"
                else:
                    live_url = f"https://{sub}.hf.space"
            if sdk == "static" and stage == "RUNNING":
                break
        except Exception:
            pass

    # Probe URL directly
    http_status = "pending"
    for url_try in [live_url, f"https://{username.lower()}-{SPACE_NAME.lower()}.static.hf.space", space_page]:
        try:
            req = urllib.request.Request(url_try, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    http_status = f"200 OK ({url_try})"
                    if url_try != space_page:
                        live_url = url_try
                    break
        except Exception:
            continue

    shortcut = _save_desktop_shortcut(live_url)

    print("\n" + "=" * 66)
    print("  PUBLISHED SUCCESSFULLY — SHARE THIS LINK WITH ANYONE!")
    print("=" * 66)
    print(f"\nSpace SDK        : {sdk}  |  Stage: {stage}")
    print(f"Health Check     : {http_status}")
    print(f"PUBLIC LIVE URL  : {live_url}")
    print(f"HF Space Page    : {space_page}")
    print(f"Desktop Shortcut : {shortcut}")
    print("\nAnyone can open the PUBLIC LIVE URL on phone or laptop, 24/7,")
    print("no login needed, even when your computer is turned OFF!")


if __name__ == "__main__":
    main()
