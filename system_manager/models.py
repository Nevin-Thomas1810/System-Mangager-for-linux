from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ProcessInfo:
    pid: int
    ppid: int
    name: str
    exe: str
    cmdline: list[str]
    cwd: str
    username: str
    status: str          
    cpu_percent: float  
    memory_rss: int      
    memory_vms: int      
    num_threads: int
    create_time: float   
    open_files: list[str] = field(default_factory=list)  
    connections: list[dict] = field(default_factory=list)  
    children: list[int] = field(default_factory=list)      


@dataclass
class ProcessExplanation:
    pid: int
    description: str      
    safe_to_kill: bool     
    safety_reason: str     


@dataclass
class DiskInfo:
    device: str
    mountpoint: str
    fstype: str
    total: int        
    used: int         
    free: int         
    percent: float    


@dataclass
class BatteryInfo:
    present: bool
    capacity: int           
    status: str             
    health: str             
    design_capacity: int    
    current_capacity: int   
    voltage: int            
    charge_rate: int        


@dataclass
class CpuInfo:
    overall_percent: float          
    per_core: list[float]           
    load_avg: tuple[float, float, float]  
    uptime_seconds: float


@dataclass
class MemoryInfo:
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
    processes: list[ProcessInfo]
    cpu: CpuInfo
    memory: MemoryInfo
    disks: list[DiskInfo]
    battery: Optional[BatteryInfo]
    timestamp: float
    system: dict
