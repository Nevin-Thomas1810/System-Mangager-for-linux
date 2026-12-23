"""GUI UI for System Manager using PySide6 (Qt for Python).

A simplistic, modern desktop app with tabs:
  - Processes: table with pid, name, cpu%, mem%, description, safety, [End Task]
  - CPU: per-core usage bars + load average + history chart
  - Memory: total/used/available bars + swap
  - Disks: partition list with usage bars
  - Battery: charge %, health, status, capacity bars
  - System: uptime, temperatures, network, services

Architecture (Qt model/view):
  - Each tab is a QWidget with its own model (QAbstractTableModel / QAbstractListModel)
  - A background QThread runs the collector loop (every ~2s) and emits a signal
    with a SystemSnapshot; the main thread updates models via that signal.
  - Kill action: UI emits a signal -> main thread calls psutil.Process(pid).terminate()
    (or kill()) -> collector refreshes.

Why PySide6 over PyQt6: same API, more permissive license (LGPL), and it's
already in your .venv.

Key classes you'll implement:
  - MainWindow(QMainWindow): central QTabWidget, status bar, menu.
  - ProcessTableModel(QAbstractTableModel): columns = PID, Name, CPU%, Mem%,
    Description, Safe?, Action button (delegate).
  - DiskListModel, BatteryModel, CpuModel, MemoryModel — simple list/table models.
  - CollectorThread(QThread): run collect+explain in a loop, emit snapshotReady(SystemSnapshot).
  - Main window connects snapshotReady -> update_all_models().

Styling: use a clean QSS stylesheet (light/dark palette) — keep it minimal.
"""

from typing import Optional
from .models import SystemSnapshot
from PySide6.QtCore import QAbstractTableModel, Qt

# --- Models for Qt views (stubs) ---

class ProcessTableModel(QAbstractTableModel):
    """QAbstractTableModel for the process table.

    Columns you need:
      0: PID (int)
      1: Name (str)
      2: CPU % (float)
      3: Memory % (float)  -- RSS / total RAM
      4: Description (str) -- from explain.py
      5: Safe to kill? (bool) -- from explain.py
      6: Action (QPushButton "End Task" via a delegate) -- only enabled if safe
    """
    def __init__(self):
        super().__init__()
        self._rows = []

    def rowCount(self, parent = None):
        return len(self._rows)
    
    def columnCount(self, parent = None):
        return 7
    
    def headerData(self, section, orientation, role = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            if section == 0:
                return "PID"
            elif section == 1:
                return "Name"
            elif section == 2:
                return "CPU%"
            elif section == 3:
                return "Mem%"
            elif section == 4:
                return "Description"
            elif section == 5:
                return "Safe?"
            elif section == 6:
                return "Action"
        return None

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        row = index.row()
        col = index.column()

        if row >= len(self._rows):
            return None
        elif col == 0:
            return self._rows[row][col]
        elif col == 1:
            return self._rows[row][col]
        elif col == 2:
            return self._rows[row][col]
        elif col == 3:
            return self._rows[row][col]
        elif col == 4:
            return self._rows[row][col]
        elif col == 5:
            return self._rows[row][col]
        elif col == 6:
            return self._rows[row][col]
        
    def update_data(self, processes, explanations):
        self.beginResetModel()

        new_rows = []
        for p, ex in zip(processes, explanations):
            mem_pct = (p.memory_rss / 8_000_000_000) * 100
            row  = (p.pid, p.name, p.cpu_percent or 0.0, 
                    mem_pct, ex.description, ex.safe_to_kill, "End Task")
            new_rows.append(row)


        self._rows = new_rows
        self.endResetModel()

        


class DiskListModel(QAbstractTableModel):
    """QAbstractListModel or QAbstractTableModel for disk partitions.

    Columns: Device, Mountpoint, FS Type, Used %, Used/Total (bar), Free.
    """
    def __init__(self):
        super().__init__()
        self._disks = []

    def update_data(self, disks: list):
        self.beginResetModel()
        self._disks = disks
        self.endResetModel()

    def rowCount(self, parent = None):
        return len(self._disks)
    def columnCount(self, parent = None):
        return 3
    def headerData(self, section, orientation, role = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            if section == 0:
                return "Device"
            elif section == 1:
                return "Used %"
            elif section == 2:
                return "Free %"
        if orientation == Qt.Vertical and role == Qt.DisplayRole:
            return self._disks[section].mountpoint if section < len(self._disks) else ""
        return None

    def data(self, index, role = Qt.DisplayRole):
        if role != Qt.DisplayRole or not index.isValid():
            return None
        row = index.row()
        col = index.column()
        if row < len(self._disks):
            d =self._disks[row]
            if col == 0:
                return d.device
            elif col == 1:
                return f"{d.percent:.1f}%"
            elif col == 2:
                return f"{(100-d.percent):.1f}%"
        return None
    
class BatteryModel:
    """Simple data holder for battery widget: capacity %, status, health,
    design vs current capacity bars, voltage, charge rate.
    """
    def __init__(self):
        raise NotImplementedError

    def update_data(self, battery: Optional[object]):
        raise NotImplementedError


class CpuModel(QAbstractTableModel):
    """Per-core usage + load avg + optional history (last 60 samples for a sparkline)."""
    def __init__(self):
        super().__init__()
        self._overall = 0.0
        self._per_core = []

    def update_data(self, cpu_info: object):
        self.beginResetModel()
        self._overall = cpu_info.overall_percent
        self._per_core = list(cpu_info.per_core)
        self.endResetModel()

    def rowCount(self, parent = None):
        return 1 + len(self._per_core)
    def columnCount(self, parent = None):
        return 1
    def headerData(self, section, orientation, role = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return "CPU %"
        if orientation == Qt.Vertical and role == Qt.DisplayRole:
            return "Overall" if section == 0 else f"Core {section-1}"
        return None
    def data(self, index, role=Qt.DisplayRole):
        if role != Qt.DisplayRole or not index.isValid():
            return None

        row = index.row()
        col = index.column()
        if row == 0:
            return self._overall
        elif 1 <= row < 1 + len(self._per_core):
            return self._per_core[row-1]
        return None

class MemoryModel(QAbstractTableModel):
    """RAM + swap bars + percentages."""
    def __init__(self):
        super().__init__()
        self._ram_pct = 0.0
        self._swap_pct = 0.0

    def update_data(self, mem_info: object):
        self.beginResetModel()
        self._ram_pct = mem_info.percent
        self._swap_pct = mem_info.swap_percent if mem_info.swap_percent else 0.0
        self.endResetModel()

    def rowCount(self, parent = None):
        return 2
    def columnCount(self, parent = None):
        return 1
    def headerData(self, section, orientation, role = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return "Usage %"
        if orientation == Qt.Vertical and role == Qt.DisplayRole:
            return "RAM" if section == 0 else "Swap"
        return None

    def data(self, index, role = Qt.DisplayRole):
        if role != Qt.DisplayRole or not index.isValid():
            return None
        row = index.row()
        if row == 0:
            return self._ram_pct
        elif row == 1:
            return self._swap_pct
        return None

class SystemModel:
    """Uptime, temperatures, network I/O, logged-in users, services."""
    def __init__(self):
        raise NotImplementedError

    def update_data(self, system_info: dict):
        raise NotImplementedError


# --- Main window ---
from PySide6.QtWidgets import(
    QApplication, QMainWindow, QTabWidget, QTableView, QVBoxLayout, QWidget, QMessageBox, QLabel, QProgressBar, QGroupBox, QHBoxLayout, QScrollArea
)

class MainWindow(QMainWindow):
    """QMainWindow with QTabWidget holding all tabs.

    Tabs (in order):
      0: Processes (ProcessTableView + ProcessTableModel)
      1: CPU (CpuWidget + CpuModel)
      2: Memory (MemoryWidget + MemoryModel)
      3: Disks (DiskView + DiskListModel)
      4: Battery (BatteryWidget + BatteryModel)
      5: System (SystemWidget + SystemModel)
    """
    def __init__(self):
        super().__init__()
        self._closing = False
        self.setWindowTitle("System Manager")
        self.resize(1000, 700)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.process_tab = QWidget()
        self.process_layout = QVBoxLayout(self.process_tab)

        self.process_table = QTableView()
        self.process_layout.addWidget(self.process_table)

        self.process_model = ProcessTableModel()
        self.process_table.setModel(self.process_model)

        self.cpu_tab = QWidget()
        self.cpu_layout = QVBoxLayout(self.cpu_tab)
        self.cpu_widget = CpuSpeedometerWidget()
        self.cpu_layout.addWidget(self.cpu_widget)
        self.tabs.addTab(self.cpu_tab, "CPU")

        self.mem_tab = QWidget()
        self.mem_layout = QVBoxLayout(self.mem_tab)
        self.mem_widget = MemSpeedometerWidget()
        self.mem_layout.addWidget(self.mem_widget)
        self.tabs.addTab(self.mem_tab, "Memory")

        self.disk_tab = QWidget()
        self.disk_layout = QVBoxLayout(self.disk_tab)
        self.discroll = QScrollArea()
        self.discroll.setWidgetResizable(True)
        self.disk_container = QWidget()
        self.disk_layout_v = QVBoxLayout(self.disk_container)
        self.discroll.setWidget(self.disk_container)
        self.disk_layout.addWidget(self.discroll)
        self.tabs.addTab(self.disk_tab, "Disks")

        self.tabs.addTab(self.process_tab,"Processes")
        
        header = self.process_table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeToContents)

        
        self.collector = CollectorThread()
        self.collector.snapshotReady.connect(self.update_all_models)
        self.collector.start()

    def update_all_models(self, snapshot, explanations):
        """Slot connected to CollectorThread.snapshotReady."""
        if self._closing:
            return
        self.process_model.update_data(snapshot.processes, explanations)

        cpu = snapshot.cpu
        self.cpu_widget.update_data(cpu.overall_percent, cpu.per_core)

        mem = snapshot.memory
        self.mem_widget.update_data(mem.percent, mem.swap_percent)

        disks = snapshot.disks
        print("DEBUG disks count:", len(disks))

        # REMOVE old disk widgets (use takeAt to properly detach from layout)
        while self.disk_container.layout().count():
            item = self.disk_container.layout().takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        # ADD new disk widgets
        for d in disks:
            w = DiskContainerWidget(d)
            w.update_data(d.percent, d.total / (1024**3), (d.free) / (1024**3))
            self.disk_container.layout().addWidget(w)

    def closeEvent(self,event):
        self._closing = True
        try:
            self.collector.snapshotReady.disconnect(self.update_all_models)
        except (TypeError, RuntimeError):
            pass

        self.collector.stop()

        if not self.collector.wait(5000):
            self.collector.terminate()
            self.collector.wait()
        event.accept()

class  CpuSpeedometerWidget(QWidget):
    """----Design for CPU and per-core progrees bars(speedometer style)"""
    def __init__(self, parent = None):
        super().__init__()
        layout = QVBoxLayout(self)

        self._overall_label = QLabel("Overall CPU: 0%")
        layout.addWidget(self._overall_label)
        self._overall_bar = QProgressBar()
        self._overall_bar.setRange(0,100)
        layout.addWidget(self._overall_bar)

        self.core_group = QGroupBox("Per-Core Usage")
        core_layout = QVBoxLayout()
        self.core_bars= []
        for i in range(1):
            bar = QProgressBar()
            bar.setRange(0,100)
            bar.setVisible(True)
            core_layout.addWidget(QLabel(f"Core {i}:"))
            core_layout.addWidget(bar)
            self.core_bars.append(bar)
        self.core_group.setLayout(core_layout)
        layout.addWidget(self.core_group)

    def update_data(self, overall: float, per_core: list[float]):
        self._overall_label.setText(f"Overall CPU: {overall:.1f}%")
        self._overall_bar.setValue(int(overall))
        for i, bar in enumerate(self.core_bars):
            if i < len(per_core):
                bar.setValue(int(per_core[i]))
            else:
                bar.setVisible(False)

class MemSpeedometerWidget(QWidget):
    """A tab showing RAM and swap usage  as progress bars."""
    def __init__(self, parent = None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        self.ram_label = QLabel("RAM: 0%")
        layout.addWidget(self.ram_label)
        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0,100)
        layout.addWidget(self.ram_bar)

        self.swap_label = QLabel("Swap: 0%")
        layout.addWidget(self.swap_label)
        self.swap_bar = QProgressBar()
        self.swap_bar.setRange(0,100)
        layout.addWidget(self.swap_bar)

    def update_data(self, ram_pct: float, swap_pct: float):
        self.ram_label.setText(f"RAM: {ram_pct:.1f}%")
        self.ram_bar.setValue(int(ram_pct))
        self.swap_label.setText(f"Swap: {swap_pct:.1f}%")
        self.swap_bar.setValue(int(swap_pct))

class DiskContainerWidget(QWidget):
    """One container widget per dsik showing used/free space."""
    def __init__(self, disk: object, parent = None):
        super().__init__(parent)
        self._disks = disk
        layout = QVBoxLayout(self)

        container = QWidget()
        container_layout = QHBoxLayout(container)

        bar = QProgressBar()
        bar.setRange(0,100)

        self.bar = bar
        container_layout.addWidget(bar)

        self.device_label = QLabel(disk.device)
        self.mount_label = QLabel(f"Mount: {disk.mountpoint}")
        self.space_label = QLabel(f"Free: 0 / 0 GB")

        layout.addWidget(container)
        layout.addWidget(self.device_label)
        layout.addWidget(self.mount_label)
        layout.addWidget(self.space_label)

    def update_data(self, used_pct: float, total_gb: float, free_gb: float):
        self.bar.setValue(int(used_pct))
        self.space_label.setText(f"Free: {free_gb:.1f} / {total_gb:.1f} GB")
from PySide6.QtCore import QThread, Signal, Qt
class CollectorThread(QThread):

    snapshotReady = Signal(object, list)

    def __init__(self):
        super().__init__()
        self._running =True

    def run(self):
        while self._running:
            snapshot = build_snapshot()
            explanations = explain_all(snapshot.processes)
            self.snapshotReady.emit(snapshot, explanations)
            self.msleep(2000)

    def stop(self):
        self._running = False
        self.wait()

# --- Entry point called from main.py ---

def run_app():
    """Create QApplication, MainWindow, start CollectorThread, exec()."""
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()
    


from PySide6.QtWidgets import QHeaderView

from .models import SystemSnapshot
from .collector import build_snapshot
from .explain import explain_all
