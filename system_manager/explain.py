"""Explain processes: what does it do, is it safe to close?

Logic here turns raw ProcessInfo into a ProcessExplanation.
"""

from typing import Optional
from .models import ProcessExplanation, ProcessInfo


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
    if proc.status == "zombie":
        return ProcessExplanation(
            pid = proc.pid,
            description = f"Zombie process.",
            safe_to_kill=True,
            safety_reason="Already dead nothing to kill."
        )
    if name.startswith("["):
        return ProcessExplanation(
            pid = proc.pid,
            description=f"Kernel thread: {name}",
            safe_to_kill=False,
            safety_reason="kernel thread - killing it can crash the system"
        )
    if proc.pid == 1 or name.startswith(("systemd","init")):
        return ProcessExplanation(
            pid=proc.pid,
            description="This is systemd",
            safe_to_kill=False,
            safety_reason="PID 1 - killing it breaks the system."
        )
    if len(proc.children) > 0:
        return ProcessExplanation(
            pid = proc.pid,
            description=f"Process with {len(proc.children)} child process(es)",
            safe_to_kill=False,
            safety_reason=f"Has {len(proc.children)} child process(es) - killing it would orpahn them."
        )
    if (proc.username or "") == "root":
        return ProcessExplanation(
            pid = proc.pid,
            description="This is root.",
            safe_to_kill=False,
            safety_reason="Runs as root - requires cofirmation"
        )
    else:
        return ProcessExplanation(
            pid = proc.pid,
            description="Default process.",
            safe_to_kill=True,
            safety_reason="Normal user process - safe to stop."
        )
   
def explain_all(processes: list[ProcessInfo]) -> list[ProcessExplanation]:
    """Return explanations for every process."""
    return [explain_process(p) for p in processes]
