# ui/table_widget.py
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtCore import Qt


class RankTableWidget(QTableWidget):
    """Table showing ranked files/directories by size."""

    HEADERS = ["#", "名称", "大小", "占比", "类型"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.setSortingEnabled(True)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)

    def update_data(self, rows: list[dict]):
        """Update table with list of dicts: name, size, size_str, percent, type."""
        self.setSortingEnabled(False)
        self.setRowCount(len(rows))
        for i, row in enumerate(rows):
            # Rank number
            rank_item = QTableWidgetItem()
            rank_item.setData(Qt.DisplayRole, i + 1)
            rank_item.setData(Qt.UserRole, i + 1)  # for sorting
            self.setItem(i, 0, rank_item)

            # Name
            name_item = QTableWidgetItem(row["name"])
            self.setItem(i, 1, name_item)

            # Size (store raw bytes for sorting)
            size_item = QTableWidgetItem()
            size_item.setData(Qt.DisplayRole, row["size_str"])
            size_item.setData(Qt.UserRole, row["size"])
            self.setItem(i, 2, size_item)

            # Percent
            pct_item = QTableWidgetItem(row["percent"])
            self.setItem(i, 3, pct_item)

            # Type
            type_item = QTableWidgetItem(row["type"])
            self.setItem(i, 4, type_item)

        self.setSortingEnabled(True)
