"""Collect system data.

Each function here returns raw facts (mostly dicts or model objects).
They are called by the UI loop; nothing is displayed here.
"""

from typing import Optional
from .models import BatteryInfo, CpuInfo, DiskInfo, MemoryInfo, ProcessInfo, SystemSnapshot
import psutil

def collect_processes() -> list[ProcessInfo]:
    """Return ProcessInfo for every process on the system.

    Use psutil.process_iter() plus /proc/<pid>/cmdline, /proc/<pid>/cwd,
    /proc/<pid>/fd (open files), /proc/<pid>/status. Record ppid, username,
    cpu_percent (needs two samples), memory, threads, and children.
    Stub: to be implemented.
    """
    if not hasattr(collect_processes, "_proc_objects"):
        collect_processes._proc_objects = {}
    proc_objects = collect_processes._proc_objects

    processes = []

      # Iterate over all PID entries that psutil can see
    for proc in psutil.process_iter(attrs=['pid', 'name', 'username', 'status', 'memory_info', 'num_threads']):
        pid = proc.pid
        try:
            if pid not in proc_objects:
                proc_objects[pid] = psutil.Process(pid)
              
            proc_obj = proc_objects[pid]

            cpu_percent = proc_obj.cpu_percent(None)

            ppid = proc.ppid()
            name = proc.name()
            username = proc.username()
            status = proc.status()
            exe = proc.exe()
            cmdline = proc.cmdline()
            cwd = proc.cwd()
            memory_rss = proc.memory_info().rss
            num_threads = proc.num_threads()
            create_time = proc.create_time()
            
              
            p = ProcessInfo(
                pid=pid, ppid=ppid, name=name, exe=exe,
                cmdline=cmdline, cwd=cwd, username=username,
                status=status, cpu_percent= cpu_percent,  # first call gives 0.0
                memory_rss=memory_rss, memory_vms=0,  # vms needs extra work
                num_threads=num_threads, create_time=create_time,
                open_files=[], connections=[], children=[]
            )
            processes.append(p)
          
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            # Skip processes we can't read
            continue

    current_pids = {p.pid for p in processes}
    for pid in list(proc_objects.keys()):
        if pid not in current_pids:
            del proc_objects[pid]

    pid_to_children = {p.pid: [] for p in processes}
    for p in processes:
          if p.ppid in pid_to_children:
              pid_to_children[p.ppid].append(p.pid)

    for p in processes:
          p.children = pid_to_children.get(p.pid, [])

    return processes

def collect_disks() -> list[DiskInfo]:
    """Return one DiskInfo per partition.

    Use psutil.disk_partitions() and psutil.disk_usage(), or parse /proc/mounts.
    Stub: to be implemented.
    """
    disks = []
    for p in psutil.disk_partitions():
        try:
            du = psutil.disk_usage(p.mountpoint)
            disks.append(DiskInfo(
                device=p.device,mountpoint=p.mountpoint,fstype=p.fstype,total=du.total,
                used=du.used,free=du.free,percent=du.percent
            ))
        except PermissionError:
            continue
    return disks


def collect_battery() -> Optional[BatteryInfo]:
    """Return BatteryInfo from /sys/class/power_supply/<type>/.

    Read capacity, status, health, design/current capacity, voltage.
    Return None if no battery exists.
    Stub: to be implemented.
    """
    import os
    import glob

    battery_dirs = glob.glob("/sys/class/power_supply/BAT*")
    if not battery_dirs:
        return None

    bat_dir = battery_dirs[0]
    
    capacity=None
    status=None
    health=None
    design_capacity=None
    current_capacity=None
    voltage=None
    charge_rate=None

    try:
        with open(os.path.join(bat_dir, "capacity")) as f:
            capacity = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        pass

    try:
        with open(os.path.join(bat_dir, "status")) as f:
            status = f.read().strip()
    except FileNotFoundError:
        pass
    health_file = glob.glob(os.path.join(bat_dir, "health"))
    if health_file:
        try:
            with open(health_file[0]) as f:
                health = f.read().strip()
        except FileNotFoundError:
            pass

    try:
        with open(os.path.join(bat_dir, "energy_full")) as f:
            current_capacity = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        pass

    try:
        with open(os.path.join(bat_dir, "energy_full_design")) as f:
            design_capacity = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        try:
            with open(os.path.join(bat_dir, "charge_full_design")) as f:
                design_capacity = int(f.read().strip())
        except (FileNotFoundError, ValueError):
            pass

    try:
        with open(os.path.join(bat_dir, "voltage_now")) as f:
            voltage = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        pass

    try:
        with open(os.path.join(bat_dir, "energy_now")) as f:
            current_capacity = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        pass

    try:
        with open(os.path.join(bat_dir, "charge_now")) as f:
            charge_rate = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        pass

    # Use capacity file as primary; calculate only as fallback when capacity file is 0
    if current_capacity is not None and design_capacity and design_capacity > 0:
        calculated = int((current_capacity / design_capacity) * 100)
        # Only use calculated value if file-based capacity wasn't available
        if capacity == 0:
            capacity = calculated

    return BatteryInfo(
        present=True,
        capacity=capacity or 0,
        status= status or "unknown",
        health= health or "unknown",
        design_capacity= design_capacity or 0,
        current_capacity= current_capacity or 0,
        voltage= voltage or 0,
        charge_rate= charge_rate or 0
    )
        

def collect_cpu() -> CpuInfo:
    """Return aggregate CPU info: overall percent, per-core percents, load avg,
    uptime. psutil.cpu_percent(interval=None, percpu=True) gives percents;
    /proc/loadavg and /proc/uptime give load and uptime.
    Stub: to be implemented.
    """
    overall = psutil.cpu_percent(interval=None)
    per_core = psutil.cpu_percent(interval=None, percpu=True)

    with open("/proc/loadavg") as f:
        load = tuple(float(x) for x in f.read().split()[:3])
    with open("/proc/uptime") as f:
        uptime, _ = map(float, f.read().split())
    return CpuInfo(
        overall_percent=overall,
        per_core=per_core,
        load_avg=load,
        uptime_seconds=uptime
    )

def collect_memory() -> MemoryInfo:
    """Return MemoryInfo from psutil.virtual_memory() and swap stats.
    Stub: to be implemented.
    """
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return MemoryInfo(
        total=vm.total, available=vm.available, used=vm.used, free=vm.free,
        percent=vm.percent,
        swap_total=swap.total,swap_used=swap.used,swap_free=swap.free,
        swap_percent=swap.percent
    )


def collect_system() -> dict:
    """Other system facts: uptime, temperatures (/sys/class/thermal),
    network counters (psutil.net_io_counters), service list (systemctl),
    logged-in users.
    Stub: to be implemented.
    """
    import os

    with open("/proc/uptime") as f:
        uptime, _ = map(float, f.read().split())
    temps = {}
    try:
        thermal_dir = "/sys/class/thermal"
        for zone in os.listdir(thermal_dir):
            if zone.startswith("thermal_zone"):
                zone_path = os.path.join(thermal_dir,zone)
                try:
                    with open(os.path.join(zone_path, "type")) as f:
                        zone_type = f.read().strip()
                    with open(os.path.join(zone_path, "temp")) as f:
                        temp = int(f.read().strip()) / 1000.0
                    temps[zone_type] = temp
                except (FileNotFoundError, ValueError):
                    continue
    except FileNotFoundError:
        pass

    net = psutil.net_io_counters()
    network = {
        "bytes_sent": net.bytes_sent,
        "bytes_recv": net.bytes_recv,
        "packets_sent": net.packets_sent,
        "packets_recv": net.bytes_recv
    }

    users = [u.name for u in psutil.users()]

    return {
        "uptime_seconds": uptime,
        "temperatures": temps,
        "network": network,
        "users": users
    }


def build_snapshot() -> SystemSnapshot:
    """Call all collect_* functions and assemble a SystemSnapshot."""
    from .models import CpuInfo, MemoryInfo, DiskInfo, BatteryInfo
    from .collector import collect_processes, collect_battery
    from time import time

    processes = collect_processes()
    cpu = collect_cpu()
    memory = collect_memory()
    disks = collect_disks()
    battery = collect_battery()
    system = collect_system()

    return SystemSnapshot(
        processes=processes,
        cpu=cpu,
        memory=memory,
        disks=disks,
        battery=battery,
        timestamp=time(),
        system = system,
    )


