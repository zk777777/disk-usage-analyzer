from PySide6.QtWidgets import QWidget, QHBoxLayout, QCheckBox, QLabel
from PySide6.QtCore import Signal
from config import FILE_TYPE_CATEGORIES


class FilterBar(QWidget):
    """Checkbox bar for filtering file type categories."""

    # Emitted when any checkbox changes; carries set of excluded categories
    filter_changed = Signal(set)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)
        self._checkboxes: dict[str, QCheckBox] = {}

        label = QLabel("过滤:")
        self._layout.addWidget(label)

        # FILE_TYPE_CATEGORIES already contains "其他", so no need to append it
        for category in FILE_TYPE_CATEGORIES.keys():
            cb = QCheckBox(category)
            cb.setChecked(True)
            cb.stateChanged.connect(self._on_change)
            self._checkboxes[category] = cb
            self._layout.addWidget(cb)

        self._layout.addStretch()

    def _on_change(self):
        excluded = set()
        for name, cb in self._checkboxes.items():
            if not cb.isChecked():
                excluded.add(name)
        self.filter_changed.emit(excluded)

    def get_excluded_categories(self) -> set[str]:
        """Return currently unchecked category names."""
        return {name for name, cb in self._checkboxes.items() if not cb.isChecked()}
