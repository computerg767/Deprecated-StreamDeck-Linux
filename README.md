# StreamController Pages — Home Lab & Dev Deck

Custom page layouts, helper scripts, and VS Code tasks for **StreamController** (`com.core447.StreamController`) configured for deck `WA3471M6ERE` on **Fedora 45**, covering homelab services, Linux commands, and Flutter multi-target game/app development (Linux, Web, and Android).

## 📂 Page Overview

| Page File | Purpose | Key Actions & Targets |
| :--- | :--- | :--- |
| **`Home Lab.json`** | Main hub for homelab, dev, and quick web/media shortcuts | Opens Gemini, YouTube, Facebook; navigates to `Arr's.json`, `Github.json`, `Commands.json`; includes dial controls (volume, next track) |
| **`Arr's.json`** | Quick browser launch for self-hosted media/index/download tools | `lidarr.computerg767.ca`, `prowlarr.computerg767.ca`, `deluge.computerg767.ca` |
| **`Commands.json`** | Dev & infrastructure command/page hub | Navigates to `Fedora.json`; placeholder slots for `Docker` and `Ansible` |
| **`Fedora.json`** | Fedora Linux workstation macros | `1x0` types `sudo dnf upgrade --refresh -y` via `OSPlugin::WriteText` |
| **`Github.json`** | Development project switcher | Navigates to `Github - Flutter.json` and `Github - Godot.json` |
| **`Github - Flutter.json`** | Flutter project page | Return button, `MatchCraft` asset slot, and `2x0` **Build All** key navigating to `Flutter Build.json` |
| **`Github - Godot.json`** | Godot project page | Return button + `MatchCraft` asset slot |
| **`Godot.json`** | Godot deck page | Currently contains a return key |
| **`VS Code.json`** | VS Code & Flutter build/maintenance page | Return key (`0x0`), **Build All** (`1x0`), **Linux** (`2x0`), **Android** (`3x0`), and **Clean & Check** (`1x1`) via `OSPlugin::RunCommand` |
| **`Flutter Build.json`** | Dedicated multi-target Flutter build page | **Build All** (`1x0`, Linux + Web + Android), **Linux** (`2x0`), **Android** (`3x0`), and **Clean & Check** (`2x1`) via `OSPlugin::RunCommand` |

## 🛠️ Scripts & VS Code Integration

- **`scripts/setup_fedora.sh`** — Installs Fedora 45 native desktop build dependencies (`clang`, `cmake`, `ninja-build`, `pkg-config`, `gtk3-devel`, `xz-devel`, `unzip`, `curl`, `git`), enables `linux-desktop` and `web` in Flutter, and runs `flutter doctor -v`.
- **`scripts/build_all.sh`** — Builds Linux release bundles, Web releases (with optional `--wasm`), and Android split-ABI release APKs into `dist/` (supports `--no-linux`, `--no-web`, `--no-android`, and `--wasm`).
- **`scripts/build_dev.sh`** — Quick single-target build helper (`linux`, `web`, or `android`) for fast local iteration.
- **`scripts/clean_check.sh`** — Runs `flutter clean && flutter pub get && flutter analyze` sequentially and stops immediately if any step fails.
- **`scripts/serve_web.sh`** — Serves `dist/web` locally on port `8080` (or a custom directory/port) for browser testing.
- **`.vscode/tasks.json`** — Adds one-click/Command Palette tasks for **Build All**, **Build All (Web with `--wasm`)**, **Quick Dev Build (Linux)**, **Clean + Pub Get + Analyze**, and **Serve Built Web (`dist/web`)**.

## 🗂️ Asset & Path Structure

Assets and page files are referenced from a Linux Flatpak StreamController setup:

- **Pages:** `/home/dev-laptop/.var/app/com.core447.StreamController/data/pages/`
- **Assets:** `/home/dev-laptop/.var/app/com.core447.StreamController/data/Assets/AssetManager/Assets/`
- **Synced Bundles:** `migrated_config.json` and `merged_streamcontroller_cleaned.json` are kept aligned with the updated page layouts and `Main.json`.

## 📝 Notes & TODOs Found in Config

- **Days Until date format fix (`com_codeNinja_DaysUntil::DaysUntilAction`):** Resolved the issue where the countdown button rendered three yellow lines by updating target/event dates from hyphenated `2027-02-07` to slash-delimited `2027/02/07` to match the plugin's `%Y/%m/%d` format (`calculate_days_until`).
- **Project path placeholder:** `RunCommand` actions in `VS Code.json` and `Flutter Build.json` reference `/home/dev-laptop/.var/app/com.core447.StreamController/data` as a placeholder path—update it to your Flutter game project directory on Fedora 45 if different.
- **Unwired buttons:** `Commands.json` (`2x0` Docker, `3x0` Ansible), `Github - Flutter.json` (`1x0` MatchCraft), and `Github - Godot.json` (`1x0` MatchCraft) currently have icons/labels without assigned `actions`.
- **Navigation target checks:** `Github - Godot.json` (`0x0`) references `Home Lab - Github.json`, and `Godot.json` (`0x0`) routes back to `Main.json` rather than `Home Lab.json`.
- **Truncation note:** The source export cuts off inside `Home Lab.json` under `dials` -> `2` -> `states` -> `0` -> `actions`.

## 🚀 Usage

1. Run `./scripts/setup_fedora.sh` once on Fedora 45 to install build dependencies and verify Flutter targets (`flutter doctor -v`).
2. Make all scripts executable with `chmod +x scripts/*.sh` and copy the `.json` page files into `/home/dev-laptop/.var/app/com.core447.StreamController/data/pages/` (adjusting paths or deck ID `WA3471M6ERE` if needed).
3. Ensure matching PNG/animated assets exist in `/home/dev-laptop/.var/app/com.core447.StreamController/data/Assets/AssetManager/Assets/` and confirm the official **OS Plugin** (`com_core447_OSPlugin`) and **Days Until** (`com_codeNinja_DaysUntil`) plugin are enabled in StreamController, with dates formatted as `YYYY/MM/DD`.
4. Reload pages in StreamController, verify your Flutter project path on the **Build All**, **Linux**, **Android**, and **Clean & Check** keys, and check any remaining unwired or WIP navigation keys.