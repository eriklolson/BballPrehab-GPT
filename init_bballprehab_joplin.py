#!/usr/bin/env python3
"""
Creates the Joplin notebook structure for:
Projects-GPT/BballPrehab
with empty Markdown notes.
"""

import os, sys, requests, yaml
from pathlib import Path

# --- Load token/base ---
BASE = os.getenv("JOPLIN_BASE", "http://127.0.0.1:41184").rstrip("/")
TOKEN = os.getenv("JOPLIN_TOKEN", "")

# Fallback: load from workspace envs.yml
if not TOKEN:
    env_path = Path("/home/erik/Workspace/ChatGPT/envs.yml")
    if env_path.exists():
        try:
            data = yaml.safe_load(env_path.read_text())
            deps = data.get("dependencies", [])
            # check for pip: or extra keys
            for dep in deps:
                if isinstance(dep, dict) and "pip" in dep:
                    continue
            # try custom vars section (if you keep secrets here)
            env_vars = data.get("env", {})
            if "JOPLIN_TOKEN" in env_vars:
                TOKEN = env_vars["JOPLIN_TOKEN"]
        except Exception as e:
            print(f"⚠️ Could not parse envs.yml: {e}", file=sys.stderr)

if not TOKEN:
    print("❌ JOPLIN_TOKEN not found (set in .env or envs.yml).")
    sys.exit(1)

def url(path, **params):
    from urllib.parse import urlencode
    params["token"] = TOKEN
    return f"{BASE}{path}?{urlencode(params)}"

def jget(path, **params):
    r = requests.get(url(path, **params), timeout=20); r.raise_for_status()
    return r.json()

def jpost(path, json):
    r = requests.post(url(path), json=json, timeout=20); r.raise_for_status()
    return r.json()

def ensure_notebook(title, parent_id=None):
    res = jget("/search", query=f'type:folder title:"{title}"').get("items", [])
    for item in res:
        if item.get("title") == title and (not parent_id or item.get("parent_id") == parent_id):
            return item["id"]
    data = {"title": title}
    if parent_id: data["parent_id"] = parent_id
    return jpost("/folders", data)["id"]

def ensure_note(title, parent_id):
    res = jget("/search", query=f'type:note title:"{title}"').get("items", [])
    for item in res:
        if item.get("title") == title and item.get("parent_id") == parent_id:
            return item["id"]
    return jpost("/notes", {"title": title, "body": "", "parent_id": parent_id})["id"]

def main():
    # Root hierarchy
    projects_id = ensure_notebook("Projects-GPT")
    bball_id    = ensure_notebook("BballPrehab", parent_id=projects_id)

    # Root instruction note
    ensure_note("_ProjectInstructions.md", bball_id)

    # Documents
    docs_id = ensure_notebook("Documents", parent_id=bball_id)

    # ActivityLogs
    logs_id = ensure_notebook("ActivityLogs", parent_id=docs_id)
    ensure_note("PhaseTrackers.md", logs_id)
    ensure_note("LogTemplate.md", logs_id)

    # Prehab
    prehab_id = ensure_notebook("Prehab", parent_id=docs_id)
    ensure_note("PrehabProtocol.md", prehab_id)
    ensure_note("AchillesCalfChecks.md", prehab_id)

    # BasketballAndFitness
    bnf_id = ensure_notebook("BasketballAndFitness", parent_id=docs_id)
    for note in [
        "SeasonPrep.md",
        "JumpshotProgram.md",
        "VertProgram.md",
        "NutritionProgram.md",
        "BigChestProgram.md",
    ]:
        ensure_note(note, bnf_id)

    print("✅ Joplin project structure created with empty Markdown docs.")

if __name__ == "__main__":
    main()
