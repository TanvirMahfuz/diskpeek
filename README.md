# Diskpeek

**Diskpeek** is a colorful, cumulative directory size analyzer for your filesystem.  
It shows directory and file sizes in a human-readable format, skipping specified folders if desired.

## Features
- Displays cumulative sizes for directories.
- Shows the current folder by default, or everything inside it with `-n`.
- Lists the biggest items first.
- Skips any folder names you choose, such as `.git` or `.venv`.
- Human-readable sizes (B, KB, MB, GB, etc.).
- Colored terminal output for better readability.
- Lightweight and easy to install.

## Installation

### 1. Clone from GitHub

```bash
git clone https://github.com/TanvirMahfuz/diskpeek.git
cd diskpeek
```

### 2. Install locally

**macOS/Linux:**
```bash
pip install -e .
```

**With pipx (safer, avoids polluting global packages):**
```bash
# macOS
brew install pipx
pipx ensurepath

# Linux
sudo apt install pipx
pipx ensurepath
source ~/.bashrc

# Install diskpeek
pipx install .
which diskpeek
```

## Usage

```bash
diskpeek [options] [directory] [folders to skip ...]
```

| Option | What it does |
|---|---|
| `-n`, `--nested` | Show everything, including all nested subfolders |
| `-d N`, `--depth N` | Show N levels of folders (default 1; not with `-n`) |
| `-s size\|name`, `--sort size\|name` | Order of items (default `size`, biggest first) |
| `-t N`, `--top N` | Show only the first N items in each folder |
| `--skip NAMES` | Leave out folders by name, separated by commas |
| `-h`, `--help` | Show help |

Skipped folders are not counted in the totals.

## Examples

```bash
diskpeek                                 # items in the current folder
diskpeek -n                              # everything
diskpeek ~/Desktop/folder --depth 2 --top 5
diskpeek --skip .git,node_modules
diskpeek . .git node_modules             # same as above
```
