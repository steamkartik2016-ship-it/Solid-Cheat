# NOVA

NOVA is a standalone Windows desktop UI showcase with a cosmetic gallery, interactive visual controls, and desktop settings.

## Important scope

NOVA is not a Fortnite tool. It does not connect to Fortnite, read or write game memory, modify game files, change account cosmetics, or provide gameplay advantages. The skin picker and feature controls are visual demonstrations only.

## Features

- Searchable sample cosmetic gallery
- Cosmetic swap preview and animated 0–100% demo progress
- Interactive visual feature switches and tuning sliders
- Always-on-top window setting
- Window opacity setting
- Dark violet desktop interface

## Build the Windows EXE with GitHub Actions

1. Create a new GitHub repository.
2. Upload the contents of this project to the repository (keep the `.github/workflows/build.yml` path).
3. Open the repository's **Actions** tab.
4. Select **Build NOVA for Windows**.
5. Click **Run workflow** (or push a commit to `main`).
6. When the workflow finishes, open its run and download the **NOVA-Windows** artifact.
7. Extract the downloaded ZIP. It contains `NOVA.exe` and this README.

## Run locally

Requires Python 3.10 or newer.

```bash
python -m pip install -r requirements.txt
python main.py
```

## Add cosmetic artwork

The starter gallery uses lightweight emoji artwork so it works offline. To add images, place your own appropriately licensed image files in `assets/skins/` and extend the `SKINS` data and `SkinCard` widget in `main.py` to load them. Do not redistribute artwork unless you have permission to do so.

## Troubleshooting

- If the app does not start locally, confirm that PySide6 installed successfully.
- If the GitHub build fails, open the Actions run and inspect the first red step.
- Windows SmartScreen may show a warning for an unsigned app built from source. Only run builds from a repository you trust.

## Project files

- `main.py` — desktop application
- `requirements.txt` — Python dependencies
- `.github/workflows/build.yml` — GitHub Actions Windows build
- `assets/skins/` — optional local cosmetic artwork
