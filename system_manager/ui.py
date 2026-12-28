from typing import Optional
from .models import SystemSnapshot
from PySide6.QtCore import QAbstractTableModel, Qt

# --- Models for Qt views (stubs) ---

class ProcessTableModel(QAbstractTableModel):
    """QAbstractTableModel for the process table.

    Columns:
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
        return 6
    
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
            return "Yes" if self._rows[row][col] else "No"
        return self._rows[row][col]
        
        
    def update_data(self, processes, explanations):
        self.beginResetModel()

        new_rows = []
        for p, ex in zip(processes, explanations):
            mem_pct = (p.memory_rss / 8_000_000_000) * 100
            row  = (p.pid, p.name, p.cpu_percent or 0.0, 
                    mem_pct, ex.description, ex.safe_to_kill)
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
    
class BatteryModel(QAbstractTableModel):
    """Simple data holder for battery widget: capacity %, status, health,
    design vs current capacity bars, voltage, charge rate.
    """
    def __init__(self):
        super().__init__()
        self._battery = None

    def update_data(self, battery: Optional[object]):
        self.beginResetModel()
        self._battery = battery
        self.endResetModel()

    def rowCount(self, parent = None):
        return 1 if self._battery else 0

    def columnCount(self, parent = None):
        return 5

    def headerData(self, section, orientation, role = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            if section == 0:
                return "Percentage"
            elif section == 1:
                return "Status"
            elif section == 2:
                return "Health"
            elif  section == 3:
                return "Capacity (MW)"
            elif section == 4:
                return "Design Capacity"
        return None

    def data(self, index, role = Qt.DisplayRole):
        if role != Qt.DisplayRole or not index.isValid():
            return None
        row = index.row()
        col = index.column()
        if row == 0 and self._battery:
            import models
            b = models.BatteryInfo()
            if col == 0:
                return f"{b.capacity}%"
            elif col == 1:
                return b.status or "unknown"
            elif col == 2:
                return b.health or "unknown"
            elif col == 3:
                return f"{b.charge_rate / 1_000_000:.2f}" #MW
            elif col == 4:
                return f"{b.design_capacity / 1_000_000:.2f}" #MW (design)
        return None

class CpuModel(QAbstractTableModel):
    """Per-core usage + load avg + optional history."""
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
        self._uptime = 0.0
        self._temps = {}
        self._network = {}
        self._users= []

    def update_data(self, system_info: dict):
        self._uptime = system_info.get("uptime_seconds", 0.0)
        self._temps = system_info.get("temperatures", {})
        self._network =  system_info.get("network", {})
        self._users = system_info.get("users", [])


# --- Main window ---
from PySide6.QtWidgets import(
    QApplication, QMainWindow, QTabWidget, QTreeView, QVBoxLayout, QWidget, QMessageBox, QLabel, QProgressBar, QGroupBox, QHBoxLayout, QScrollArea, QAbstractItemView
)

class MainWindow(QMainWindow):
    """QMainWindow with QTabWidget holding all tabs.

    Tabs:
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

        
        self.process_table = QTreeView()
        self.process_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.process_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.process_table.setAlternatingRowColors(True)
        self.process_layout.addWidget(self.process_table)

        self.process_model = ProcessTreeModel()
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

        self.battery_tab = QWidget()
        self.battery_layout = QVBoxLayout(self.battery_tab)
        self.battery_widget = BatteryWidget()
        self.battery_layout.addWidget(self.battery_widget)
        self.battery_model = BatteryModel()
        self.tabs.addTab(self.battery_tab, "Battery")

        self.system_tab = QWidget()
        self.system_layout = QVBoxLayout(self.system_tab)
        self.system_widget = SystemWidget()
        self.system_layout.addWidget(self.system_widget)
        self.tabs.addTab(self.system_tab, "System")

        self.tabs.addTab(self.process_tab,"Processes")
        
        header = self.process_table.header()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeToContents)

        self.end_task_btn = QPushButton("End Task")
        self.end_task_btn.setEnabled(False)
        self.process_layout.addWidget(self.end_task_btn)
        self.end_task_btn.clicked.connect(self.end_task)

        self.process_table.selectionModel().selectionChanged.connect(
            lambda: self.end_task_btn.setEnabled(bool(self.process_table.selectionModel().selectedRows()))
        )
        
        self.collector = CollectorThread()
        self.collector.snapshotReady.connect(self.update_all_models)
        self.collector.start()

    def update_all_models(self, snapshot, explanations):
        """Slot connected to CollectorThread.snapshotReady."""
        if self._closing:
            return
        selected_path, expanded_paths = self._capture_tree_state()

        self.process_model.update_data(snapshot.processes, explanations)

        from PySide6.QtCore import QModelIndex, QItemSelectionModel
        for path in expanded_paths:
            idx = self._path_to_index(path)
            if idx.isValid():
                self.process_table.expand(idx)

        if selected_path:
            idx = self._path_to_index(selected_path)
            if idx.isValid():
                self.process_table.selectionModel().select(
                    idx,
                    QItemSelectionModel.SelectionFlag.Select
                    | QItemSelectionModel.SelectionFlag.Rows
                )
        
        cpu = snapshot.cpu
        self.cpu_widget.update_data(cpu.overall_percent, cpu.per_core)

        mem = snapshot.memory
        self.mem_widget.update_data(mem.percent, mem.swap_percent)

        battery = snapshot.battery
        self.battery_model.update_data(battery)
        if hasattr(self, 'battery_widget'):
            self.battery_widget.update_data(battery)
        system = snapshot.system
        self.system_widget.update_data(system)
        disks = snapshot.disks
        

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

    def _index_to_path(self, index):
        path = []
        while index.isValid():
            path.append((index.row(), index.column()))
            index = index.parent()
        return tuple(reversed(path))

    def _path_to_index(self, path):
        parent = QModelIndex()
        idx = QModelIndex()
        for row, col in path:
            idx = self.process_model.index(row, col, parent)
            if not idx.isValid():
                return QModelIndex()
            parent = idx
        return idx

    def _capture_tree_state(self):
        sel = self.process_table.selectionModel().selectedRows()
        selected = self._index_to_path(sel[0]) if sel else None

        expanded = []
        def walk(parent_idx):
            for row in range(self.process_model.rowCount(parent_idx)):
                idx = self.process_model.index(row, 0, parent_idx)
                if self.process_table.isExpanded(idx):
                    expanded.append(self._index_to_path(idx))
                    walk(idx)
        walk(QModelIndex())
        return selected, expanded
    
    
    def end_task(self, pid: int):
        from PySide6.QtWidgets import QMessageBox
        import psutil

        selected = self.process_table.selectionModel().selectedRows()
        if not selected:
            return
        index = selected[0]
        node = index.internalPointer()
        pids = self.process_model.get_pids_for_node(node)

        if not pids:
            QMessageBox.warning(self, "Error", "No process to terminate.")
            return

        is_group = node.data.get("is_group", False)
        unsafe = False

        if is_group:
            for child in node.children:
                if not child.data.get("safe_to_kill", False):
                    unsafe = True
                    break

        else:
            unsafe = not node.data.get("safe_to_kill", False)

        if unsafe:
            count = len(pids)
            reply = QMessageBox.warning(
                self,
                "Warning",
                f"Closing process {count} process(es) may harm your system. Are you sure you want to continue?",
                QMessageBox.Ok | QMessageBox.Cancel,
                QMessageBox.Cancel
            )
            if reply == QMessageBox.Cancel:
                return            
        for pid in pids:
            try:
                proc = psutil.Process(pid)
                proc.terminate()

                try:
                    proc.wait(timeout=3)
                except psutil.TimeoutExpired:
                    proc.kill()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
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

from PySide6.QtCore import QAbstractItemModel, QModelIndex, Qt

class ProcessTreeNode:
    def __init__(self, data, parent = None):
        self.data = data
        self.parent = parent
        self.children = []

class ProcessTreeModel(QAbstractItemModel):
    def __init__(self):
        super().__init__()
        self._root_nodes = []

    def update_data(self, processes, explanations):
        self.beginResetModel()

        groups = {}
        for p, ex in zip(processes, explanations):
            name = p.name or "unknown"
            if name not in groups:
                groups[name] = []
            groups[name].append((p, ex))

        self._root_nodes = []
        for name in sorted(groups.keys()):
            items = groups[name]
            total_cpu = sum(p.cpu_percent or 0 for p, _ in items)
            total_mem = sum(p.memory_rss for p, _ in items)
            any_safe = all(ex.safe_to_kill for _, ex in items)

            group_node = ProcessTreeNode({
                "name":name,
                "pid": None,
                "cpu_percent": total_cpu,
                "memory_rss": total_mem,
                "description": f"{len(items)} instances",
                "safe_to_kill": any_safe,
                "is_group": True,
            })

            for proc, ex in items:
                child = ProcessTreeNode({
                    "name": proc.name or "unknown",
                    "pid": proc.pid,
                    "cpu_percent": proc.cpu_percent or 0.0,
                    "memory_rss": proc.memory_rss,
                    "description": ex.description,
                    "safe_to_kill": ex.safe_to_kill,
                    "is_group": False,
                }, parent = group_node)
                group_node.children.append(child)

            self._root_nodes.append(group_node)

        self.endResetModel()

    def index(self, row, column, parent=QModelIndex()):
        if not self.hasIndex(row, column, parent):
            return QModelIndex()

        if not parent.isValid():
            node = self._root_nodes[row]
        else:
            parent_node = parent.internalPointer()
            node = parent_node.children[row]

        return self.createIndex(row, column, node)

    def parent(self, index):
        if not index.isValid():
            return QModelIndex()

        node = index.internalPointer()
        parent_node = node.parent

        if parent_node is None:
            return QModelIndex()

        grandparent = parent_node.parent
        if grandparent is None:
            return QModelIndex()

        row = grandparent.children.index(parent_node)
        return self.createIndex(row, 0, parent_node)

    def rowCount(self, parent = QModelIndex()):
        if not parent.isValid():
            return len(self._root_nodes)
        node = parent.internalPointer()
        return len(node.children)

    def columnCount(self, parent = QModelIndex()):
        return 6

    def data(self,index, role = Qt.DisplayRole):
        if not index.isValid():
            return None
        node = index.internalPointer()
        col = index.column()

        if role == Qt.DisplayRole:
            if col == 0:
                return node.data.get("name", "Unknown")
            elif col == 1:
                pid = node.data.get("pid")
                return str(pid) if pid else ""
            elif col == 2:
                return f"{node.data.get('cpu_percent', 0):.1f}"
            elif col == 3:
                mem = node.data.get("memory_rss", 0)
                return f"{mem / (1024 * 1024):.1f} MB"
            elif col == 4:
                return node.data.get("description", "")
            elif col == 5:
                safe = node.data.get("safe_to_kill", False)
                return "Yes" if safe else "No"
        return None

    def headerData(self, section, orientation, role = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            headers = ["Name", "PID", "CPU%", "Mem%", "Description", "Safe?"]
            if 0 <= section < len(headers):
                return headers[section]
            return None

    def flags(self, index):
        if not index.isValid():
            return Qt.NoItemFlags
        return Qt.ItemIsEnabled | Qt.ItemIsSelectable

    def get_pids_for_node(self, node):
        if not node.data.get("is_group", False):
            pid = node.data.get("pid")
            return [pid] if pid else []
        pids = []
        for child in node.children:
            pid = child.data.get("pid")
            if pid:
                pids.append(pid)

        return pids
    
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

        self.sparkline = SparklineWidget(color="#0078d4")
        layout.addWidget(self.sparkline)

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
        self.sparkline.add_sample(overall)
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

        self.ram_sparkline = SparklineWidget(color="#23a745")
        layout.addWidget(self.ram_sparkline)

        self.swap_label = QLabel("Swap: 0%")
        layout.addWidget(self.swap_label)
        self.swap_bar = QProgressBar()
        self.swap_bar.setRange(0,100)
        layout.addWidget(self.swap_bar)

    def update_data(self, ram_pct: float, swap_pct: float):
        self.ram_label.setText(f"RAM: {ram_pct:.1f}%")
        self.ram_bar.setValue(int(ram_pct))
        self.ram_sparkline.add_sample(ram_pct)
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

class BatteryWidget(QWidget):
    def __init__(self, parent = None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        self.percent_label = QLabel("Battery: 0%")
        layout.addWidget(self.percent_label)
        self.percent_bar = QProgressBar()
        self.percent_bar.setRange(0, 100)

        self.status_label = QLabel("Status: Unknown")
        layout.addWidget(self.status_label)
        

        self.capacity_label = QLabel("Charge Rate: 0.00 MW")
        layout.addWidget(self.capacity_label)
        self.design_label = QLabel("Design Capacity: 0.0 MW")
        layout.addWidget(self.design_label)

    def update_data(self, battery):
        if battery:
            self.percent_label.setText(f"Battery: {battery.capacity}%")
            self.percent_bar.setValue(battery.capacity)
            self.status_label.setText(f"Status: {battery.status}")
            self.capacity_label.setText(f"Charge Rate: {battery.charge_rate / 1_000_000:.2f} MW")
            self.design_label.setText(f"Design Capacity: {battery.design_capacity / 1_000_000:.2f} MW")
        else:
            self.percent_label.setText("Battery: No battery")
            self.percent_bar.setValue(0)
            self.status_label.setText("Status: unknown")
            self.capacity_label.setText("Charge Rate: 0.00 MW")
            self.capacity_label.setText("Design Capacity: 0.00 MW")

class SystemWidget(QWidget):
    def __init__(self, parent = None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        self.uptime_label = QLabel("Uptime: 0 hours")
        layout.addWidget(self.uptime_label)

        self.temp_group =  QGroupBox("Temperatures")
        temp_layout = QVBoxLayout()
        self.temp_bars= []
        self.temp_labels = []
        self.temp_group.setLayout(temp_layout)
        layout.addWidget(self.temp_group)

        self.net_label = QLabel("Network: 0 sent / 0 recv")
        layout.addWidget(self.net_label)

        self.users_label = QLabel("users: none")
        layout.addWidget(self.users_label)

    def update_data(self, system_info: dict):
        uptime = system_info.get("uptime_seconds", 0.0)
        hours = uptime / 3600
        self.uptime_label.setText(f"Uptime: {hours:.1f} hours")

        temps = system_info.get("temperatures", {})

        while self.temp_group.layout().count():
            item = self.temp_group.layout().takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        for zone, temp in temps.items():
            label = QLabel(f"{zone}: {temp:.1f} degree(C)")
            self.temp_group.layout().addWidget(label)

        net = system_info.get("network", {})
        sent = net.get("bytes_sent", 0) / (1024 ** 3)
        recv = net.get("bytes_recv", 0) / (1024 ** 3)
        self.net_label.setText(f"Network: {sent:.2f} GB sent / {recv:.2f} GB recv")

        users = system_info.get("users", [])
        self.users_label.setText(f"Users: {', '.join(users) if users else 'none'}")
from PySide6.QtCore import QThread, Signal, Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QFont

class SparklineWidget(QWidget):
    def __init__(self, max_samples = 60, color = "#0078d4", parent = None):
        super().__init__(parent)
        self.max_samples = max_samples
        self.color = color
        self.samples = []
        self.setMinimumHeight(80)

    def add_sample(self, value):
        self.samples.append(value)
        if len(self.samples) > self.max_samples:
            self.samples.pop(0)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        margin = 4
        plot_w = w - 2 * margin
        plot_h = h - 2 * margin

        painter.fillRect(0, 0, w, h, QColor("#312f2f"))

        if len(self.samples) < 2:
            painter.end()
            return

        pen = QPen(QColor(self.color), 2)
        painter.setPen(pen)

        for i in range(len(self.samples) - 1):
            x1 = margin + (i / (self.max_samples - 1)) * plot_w
            x2 = margin + ((i + 1) / (self.max_samples - 1)) * plot_w
            y1 = margin + plot_h - (self.samples[i] / 100.0) * plot_h
            y2 = margin + plot_h - (self.samples[i + 1] / 100.0) * plot_h
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        painter.end()

from PySide6.QtWidgets import QStyledItemDelegate, QPushButton, QStyleOptionViewItem, QStyle
from PySide6.QtCore import Qt, Signal, QModelIndex, QEvent

class EndTaskDelegate(QStyledItemDelegate):
    clicked = Signal(int)

    def __init__(self, parent = None):
        super().__init__(parent)

    def paint(self, painter, option, index):
        if index.column() == 6:
            safe = index.model().index(index.row(), 5).data()
            button = QPushButton("End Task")
        button.setEnabled(safe is True)
        button_rect = option.rect.adjusted(4, 4, -4, -4)
        button.setGeometry(button_rect)
        button.render(painter, button_rect.topLeft())
        
        super().paint(painter, option, index)

    def editorEvent(self, event, model, option, index):
        if event.type() == QEvent.MouseButtonRelease and index.column() == 6:
            pid = model.index(index.row(), 0).data()
            self.clicked.emit(pid)
            return True
        return super().editorEvent(event, model, option, index)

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
