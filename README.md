# System Manager for Linux

A desktop system monitor I built for Linux. I used psutil and PySide6 for ts. 
-**NOTE**:- debian based system only and has only been tested on Ubuntu.

## What it does

- **Processes tab** — This tab shows you running processes and also shows you which processes are safe to kill or not. Unsafe processes are killable but you it will give a warning message as the process maybe related to system.
- **CPU & Memory** — These 2 tabs shows cpu and memory usage in the pc.
- **Disks** — This tab shows you the different paritions and how much space is left.
- **Battery** — This tab shows you the battery level, charge rate and design capcity
- **System** — This tab shows you the the uptime, temperatures, network sent and recv and also users.

## Install

Download the `.deb` from the [Releases](https://github.com/Nevin-Thomas1810/System-Mangager-for-linux/releases) page, then:

```bash
sudo apt install ./system-manager_0.1.0.deb
```

Dependencies (`python3`, `psutil`, PySide6) are automatically installed. After install, launch it from your app menu (search "System Manager") or run `system-manager` in a terminal.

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

- Linux
- Python 3.10+
- PySide6, psutil

## License

MIT — see [LICENSE](LICENSE).