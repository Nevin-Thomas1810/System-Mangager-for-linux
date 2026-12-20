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

        


class DiskListModel:
    """QAbstractListModel or QAbstractTableModel for disk partitions.

    Columns: Device, Mountpoint, FS Type, Used %, Used/Total (bar), Free.
    """
    def __init__(self):
        raise NotImplementedError

    def update_data(self, disks: list):
        raise NotImplementedError


class BatteryModel:
    """Simple data holder for battery widget: capacity %, status, health,
    design vs current capacity bars, voltage, charge rate.
    """
    def __init__(self):
        raise NotImplementedError

    def update_data(self, battery: Optional[object]):
        raise NotImplementedError


class CpuModel:
    """Per-core usage + load avg + optional history (last 60 samples for a sparkline)."""
    def __init__(self):
        raise NotImplementedError

    def update_data(self, cpu_info: object):
        raise NotImplementedError


class MemoryModel:
    """RAM + swap bars + percentages."""
    def __init__(self):
        raise NotImplementedError

    def update_data(self, mem_info: object):
        raise NotImplementedError


class SystemModel:
    """Uptime, temperatures, network I/O, logged-in users, services."""
    def __init__(self):
        raise NotImplementedError

    def update_data(self, system_info: dict):
        raise NotImplementedError


# --- Main window ---
from PySide6.QtWidgets import(
    QApplication, QMainWindow, QTabWidget, QTableView, QVBoxLayout, QWidget, QMessageBox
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

        header = self.process_table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeToContents)

        self.tabs.addTab(self.process_tab,"Processes")

        self.collector = CollectorThread()
        self.collector.snapshotReady.connect(self.update_all_models)
        self.collector.start()

    def update_all_models(self, snapshot, explanations):
        """Slot connected to CollectorThread.snapshotReady."""
        self.process_model.update_data(snapshot.processes, explanations)

    def closeEvent(self,event):
        self.collector.stop()
        event.accept()

# --- Background collector thread ---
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
