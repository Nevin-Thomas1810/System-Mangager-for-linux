"""Explain processes: what does it do, is it safe to close?

Logic here turns raw ProcessInfo into a ProcessExplanation.
"""

from typing import Optional
from .models import ProcessExplanation, ProcessInfo

UNSAFE_PROCESSES = {
    #Kernel-level
    "systemd", "init", "kthreadd",
    #SYS daemons
    "dbus-daemon", "dbus-broker", "systemd-journald", "systemd-udevd",
    "systemd-logind", "NetworkManager", "wpa_supplicant", "sshd",
    "polkit", "polkitd", "systemd-resolved", "systemd-networkd",
    "systemd-timesyncd", "rsyslogd", "cron", "anacron",
    #Display/session
    "Xorg","Xwayland", "gnome-shell", "kwin_wayland", "sway",
    "gnome-keyring-daemon", "gdm3", "sddm", "lightdm",
    #Storage
    "mdadm", "multipathd",
    #Shells
    "bash","sh","zsh","fish"
}

def explain_process(proc: ProcessInfo) -> ProcessExplanation:
    """Build a ProcessExplanation for one ProcessInfo.

    Steps:
    1. Describe: use exe path + cmdline + cwd + open files to write a
       plain-English summary ("what does this process do?").
    2. Safety: apply rules — zombie, kernel thread, pid 1, systemd service,
       has children, root/system user.

    Stub: to be implemented.
    """
    name = proc.name or ""

    if name.startswith("["):
        return ProcessExplanation(
            pid = proc.pid,
            description=f"Kernel thread: {name}",
            safe_to_kill=False,
            safety_reason="kernel thread - killing it can crash the system"
        )
    if proc.pid in (1,2):
        return ProcessExplanation(
            pid=proc.pid,
            description=f"Critical system process: {name}",
            safe_to_kill=False,
            safety_reason="PID 1 - killing it breaks the system."
        )
    if name in UNSAFE_PROCESSES:
        return ProcessExplanation(
            pid = proc.pid,
            description=f"System process: {name}",
            safe_to_kill=False,
            safety_reason=f"{name} is a core system process - killing it may break the system"
        )
    if proc.ppid == 1 and (proc.username or "") == "root":
        return ProcessExplanation(
            pid = proc.pid,
            description=f"System Service: {name}",
            safe_to_kill=False,
            safety_reason="Managed by systemd - use systemctl stop <unit>"
        )

    if proc.exe and proc.exe.startswith(("/usr/lib/systemd", "/usr/sbin", "/usr/libexec", "/usr/bin/dbus")):
        return ProcessExplanation(
            pid=proc.pid,
            description=f"System executable: {name}",
            safe_to_kill=False,
            safety_reason="System binary - likely a core service"
        )
    
    if proc.status == "zombie":
        return ProcessExplanation(
            pid = proc.pid,
            description = f"Zombie process.",
            safe_to_kill=True,
            safety_reason="Already dead nothing to kill."
        )
    
    if len(proc.children) > 0:
        return ProcessExplanation(
            pid = proc.pid,
            description=f"Process with {len(proc.children)} child process(es)",
            safe_to_kill=False,
            safety_reason=f"Has {len(proc.children)} child process(es) - killing it would orphan them."
        )
    
    if proc.exe and proc.exe.startswith(("/home/","/opt","/usr/local/bin/", "/snap/")):
        return ProcessExplanation(
            pid=proc.pid,
            description=f"User application: {name}",
            safe_to_kill=True,
            safety_reason="User application - safe to stop."
        )
    
    return ProcessExplanation(
        pid = proc.pid,
        description="Unknown process - requires confirmation",
        safe_to_kill=True,
        safety_reason="Unknown process - confirm before killing"
    )
   
def explain_all(processes: list[ProcessInfo]) -> list[ProcessExplanation]:
    """Return explanations for every process."""
    return [explain_process(p) for p in processes]
