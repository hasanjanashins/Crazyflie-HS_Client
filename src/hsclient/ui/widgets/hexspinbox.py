#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#     ||          ____  _ __
#  +------+      / __ )(_) /_______________ _____  ___
#  | 0xBC |     / __  / / __/ ___/ ___/ __ `/_  / / _ \
#  +------+    / /_/ / / /_/ /__/ /  / /_/ / / /_/  __/
#   ||  ||    /_____/_/\__/\___/_/   \__,_/ /___/\___/
#
#  Copyright (C) 2011-2023 Bitcraze AB
#
#  Crazyflie Nano Quadcopter Client
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 2
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.

#  You should have received a copy of the GNU General Public License along with
#  this program; if not, write to the Free Software Foundation, Inc.,
#  51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.

"""
This class provides a spin box with hexadecimal numbers and arbitrarily length
(i.e. not limited by 32 bit).
"""

from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QAbstractSpinBox

__author__ = 'Bitcraze AB'
__all__ = ['HexSpinBox', 'setup_drone_id_spinbox']


class HexSpinBox(QAbstractSpinBox):
    valueChanged = pyqtSignal(object)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        regexp = QRegularExpression('^0x[0-9A-Fa-f]{1,10}$')
        self.validator = QRegularExpressionValidator(regexp)
        self.setValue(0)

    def validate(self, text, pos):
        return self.validator.validate(text, pos)

    def textFromValue(self, value):
        return "0x%X" % value

    def valueFromText(self, text):
        return int(str(text), 0)

    def setValue(self, value):
        self._value = value
        self.lineEdit().setText(self.textFromValue(value))
        self.valueChanged.emit(self._value)

    def value(self):
        self._value = self.valueFromText(self.lineEdit().text())
        return self._value

    def stepBy(self, steps):
        self.setValue(self._value + steps)

    def stepEnabled(self):
        return (QAbstractSpinBox.StepEnabledFlag.StepUpEnabled | QAbstractSpinBox.StepEnabledFlag.StepDownEnabled)

    def is_text_different_from_value(self):
        return self._value != self.valueFromText(self.lineEdit().text())

    def setEnabled(self, enabled):
        super().setEnabled(enabled)
        if hasattr(self, '_drone_id_spinbox') and self._drone_id_spinbox:
            self._drone_id_spinbox.setEnabled(enabled)


def setup_drone_id_spinbox(hex_spinbox, grid_layout_row=None):
    from PyQt6.QtWidgets import QLabel, QSpinBox, QHBoxLayout, QGridLayout, QBoxLayout

    # Create the label and the spinbox
    label = QLabel("Drone ID:")
    label.setToolTip("Decimal representation of the last byte of the radio address (0-255)")

    spinbox = QSpinBox()
    spinbox.setRange(0, 255)
    spinbox.setMaximumWidth(70)
    spinbox.setToolTip("Decimal representation of the last byte of the radio address (0-255)")

    # Insert into layout next to hex_spinbox
    parent = hex_spinbox.parentWidget()
    layout = parent.layout() if parent else None
    if layout:
        if isinstance(layout, QGridLayout) and grid_layout_row is not None:
            # Find the position of the widget in the grid layout to replace it with a nested QHBoxLayout
            index = layout.indexOf(hex_spinbox)
            if index != -1:
                row, column, rowSpan, colSpan = layout.getItemPosition(index)
                layout.removeWidget(hex_spinbox)
                hbox = QHBoxLayout()
                hbox.setContentsMargins(0, 0, 0, 0)
                hbox.addWidget(hex_spinbox)
                hbox.addWidget(label)
                hbox.addWidget(spinbox)
                layout.addLayout(hbox, row, column, rowSpan, colSpan)
        elif isinstance(layout, QBoxLayout):
            index = layout.indexOf(hex_spinbox)
            if index != -1:
                layout.insertWidget(index + 1, label)
                layout.insertWidget(index + 2, spinbox)

    # Setup bidirectional connection
    def on_hex_changed(value):
        last_byte = value & 0xFF
        if spinbox.value() != last_byte:
            spinbox.blockSignals(True)
            spinbox.setValue(last_byte)
            spinbox.blockSignals(False)

    def on_decimal_changed(decimal_value):
        current_hex = hex_spinbox.value()
        new_hex = (current_hex & ~0xFF) | decimal_value
        if hex_spinbox.value() != new_hex:
            hex_spinbox.blockSignals(True)
            hex_spinbox.setValue(new_hex)
            hex_spinbox.blockSignals(False)

    hex_spinbox.valueChanged.connect(on_hex_changed)
    spinbox.valueChanged.connect(on_decimal_changed)

    # Enable/disable sync
    hex_spinbox._drone_id_spinbox = spinbox

    # Initialize
    on_hex_changed(hex_spinbox.value())
    spinbox.setEnabled(hex_spinbox.isEnabled())

    return spinbox
