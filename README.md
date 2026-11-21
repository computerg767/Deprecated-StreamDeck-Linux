# StreamController Pages — Home Lab & Dev Deck

Custom page layouts for **StreamController** (`com.core447.StreamController`) configured for deck `WA3471M6ERE`, covering homelab services, Linux commands, and app/game development workflows.

## 📂 Page Overview

| Page File | Purpose | Key Actions & Targets |
| :--- | :--- | :--- |
| **`Home Lab.json`** | Main hub for homelab, dev, and quick web/media shortcuts | Opens Gemini, YouTube, Facebook; navigates to `Arr's.json`, `Github.json`, `Commands.json`; includes dial controls (volume, next track) |
| **`Arr's.json`** | Quick browser launch for self-hosted media/index/download tools | `lidarr.computerg767.ca`, `prowlarr.computerg767.ca`, `deluge.computerg767.ca` |
| **`Commands.json`** | Dev & infrastructure command/page hub | Navigates to `Fedora.json`; placeholder slots for `Docker` and `Ansible` |
| **`Fedora.json`** | Fedora Linux workstation macros | `1x0` types `sudo dnf upgrade --refresh -y` via `OSPlugin::WriteText` |
| **`Github.json`** | Development project switcher | Navigates to `Github - Flutter.json` and `Github - Godot.json` |
| **`Github - Flutter.json`** | Flutter project page | Return button + `MatchCraft` asset slot |
| **`Github - Godot.json`** | Godot project page | Return button + `MatchCraft` asset slot |
| **`Godot.json`** | Godot deck page | Currently contains a return key |

## 🗂️ Asset & Path Structure

Assets and page files are referenced from a Linux Flatpak StreamController setup:

* **Pages:** `/home/dev-laptop/.var/app/com.core447.StreamController/data/pages/`
* **Assets:** `/home/dev-laptop/.var/app/com.core447.StreamController/data/Assets/AssetManager/Assets/`

## 📝 Notes & TODOs Found in Config

* **Unwired buttons:** `Commands.json` (`2x0` Docker, `3x0` Ansible), `Github - Flutter.json` (`1x0` MatchCraft), and `Github - Godot.json` (`1x0` MatchCraft) currently have icons/labels without assigned `actions`.
* **Navigation target checks:** `Github - Godot.json` (`0x0`) references `Home Lab - Github.json`, and `Godot.json` (`0x0`) routes back to `Main.json` rather than `Home Lab.json`.
* **Truncation note:** The source export cuts off inside `Home Lab.json` under `dials` -> `2` -> `states` -> `0` -> `actions`.

## 🚀 Usage

1. Copy the `.json` page files into `/home/dev-laptop/.var/app/com.core447.StreamController/data/pages/` (adjusting paths/deck ID if running on another machine or user).
2. Ensure matching PNG/animated assets exist in `/home/dev-laptop/.var/app/com.core447.StreamController/data/Assets/AssetManager/Assets/`.
3. Reload pages in StreamController and verify any unwired or WIP navigation keys.
