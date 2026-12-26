"""Data models for System Manager.

Define typed dataclasses that represent the information this tool displays.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ProcessInfo:
    """Represents a single process with all collected facts."""
    pid: int
    ppid: int
    name: str
    exe: str
    cmdline: list[str]
    cwd: str
    username: str
    status: str          # e.g. "running", "sleeping", "zombie", "dead"
    cpu_percent: float   # 0-100 per core; need two samples
    memory_rss: int      # bytes (resident set size)
    memory_vms: int      # bytes (virtual memory size)
    num_threads: int
    create_time: float   # unix timestamp
    open_files: list[str] = field(default_factory=list)  # paths
    connections: list[dict] = field(default_factory=list)  # simplified net connections
    children: list[int] = field(default_factory=list)      # child PIDs


@dataclass
class ProcessExplanation:
    """Human-readable explanation + safety verdict for a process."""
    pid: int
    description: str       # one-sentence plain English: what does this process do?
    safe_to_kill: bool     # True = safe to end, False = warn/require confirmation
    safety_reason: str     # why safe or unsafe (for UI tooltip)


@dataclass
class DiskInfo:
    """Disk partition usage."""
    device: str
    mountpoint: str
    fstype: str
    total: int        # bytes
    used: int         # bytes
    free: int         # bytes
    percent: float    # used / total * 100


@dataclass
class BatteryInfo:
    """Battery status and health."""
    present: bool
    capacity: int           # current charge %
    status: str             # "charging", "discharging", "full", "unknown"
    health: str             # "good", "full", "dead", "unknown"
    design_capacity: int    # mWh or µAh
    current_capacity: int   # mWh or µAh
    voltage: int            # µV
    charge_rate: int        # µW (positive = charging, negative = discharging)


@dataclass
class CpuInfo:
    """Aggregate CPU information."""
    overall_percent: float          # system-wide %
    per_core: list[float]           # per-core %
    load_avg: tuple[float, float, float]  # 1, 5, 15 min
    uptime_seconds: float


@dataclass
class MemoryInfo:
    """System memory information."""
    total: int
    available: int
    used: int
    free: int
    percent: float
    swap_total: int
    swap_used: int
    swap_free: int
    swap_percent: float


@dataclass
class SystemSnapshot:
    """Complete snapshot of the system at one point in time."""
    processes: list[ProcessInfo]
    cpu: CpuInfo
    memory: MemoryInfo
    disks: list[DiskInfo]
    battery: Optional[BatteryInfo]
    timestamp: float
    system: dict
