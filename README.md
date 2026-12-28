# System Manager for Linux

A desktop system monitor I built for Linux — think Task Manager but with a few extra things. Shows running processes (with a plain-English description of what each one does and whether it's safe to kill), CPU/memory graphs, disk usage, battery info, and general system details.

Built with PySide6 and psutil.

## What it does

- **Processes tab** — list of running processes, grouped, with an "End Task" button. Each process gets a description and a safe-to-kill flag so you don't accidentally terminate something important.
- **CPU & Memory** — live graphs of CPU and RAM usage.
- **Disks** — partition usage.
- **Battery** — charge level, status, health, design vs current capacity.
- **System** — general system info.

## Install

Download the `.deb` from the [Releases](https://github.com/Nevin-Thomas1810/System-Mangager-for-linux/releases) page, then:

```bash
sudo apt install ./system-manager_0.1.0.deb
```

Dependencies (`python3`, `psutil`, PySide6) are pulled in automatically by apt. After install, launch it from your app menu (search "System Manager") or run `system-manager` in a terminal.

To uninstall:

```bash
sudo apt remove system-manager
```

## Running from source

```bash
git clone https://github.com/Nevin-Thomas1810/System-Mangager-for-linux.git
cd System-Mangager-for-linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Requirements

- Linux (tested on Ubuntu/Debian)
- Python 3.10+
- PySide6, psutil

## Status

Early — version 0.1.0. Disks tab and a few bits are still being polished. Feedback and PRs welcome.

## License

No license file yet — treat as all rights reserved for now.