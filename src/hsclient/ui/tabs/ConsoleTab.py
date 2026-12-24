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
The console tab is used as a console for printouts from the Crazyflie.
"""

import logging

from PyQt6 import uic, QtWidgets, QtCore
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QTextCursor

import hsclient
from hsclient.ui.tab_toolbox import TabToolbox

__author__ = 'Bitcraze AB'
__all__ = ['ConsoleTab']

logger = logging.getLogger(__name__)

console_tab_class = uic.loadUiType(hsclient.module_path +
                                   "/ui/tabs/consoleTab.ui")[0]


class ConsoleTab(TabToolbox, console_tab_class):
    """Console tab for showing printouts from Crazyflie"""
    _link_established_signal = pyqtSignal(str)
    _connected_signal = pyqtSignal(str)
    _disconnected_signal = pyqtSignal(str)
    _update = pyqtSignal(str)

    def __init__(self, helper):
        super(ConsoleTab, self).__init__(helper, 'Console')
        self.setupUi(self)

        self._isConnected = False

        # Sequence test state variables
        self._seq_timer = QtCore.QTimer()
        self._seq_timer.timeout.connect(self._motor_seq_tick)
        self._seq_is_running = False
        self._seq_current_motor = 1
        self._seq_time_remaining = 0.0
        self._seq_step_duration = 3.0

        # Manual test state variables
        self._manual_timer = QtCore.QTimer()
        self._manual_timer.timeout.connect(self._manual_timer_tick)
        self._manual_is_running = False
        self._manual_time_remaining = 0.0

        # Always wrap callbacks from Crazyflie API though QT Signal/Slots
        # to avoid manipulating the UI when rendering it
        self._link_established_signal.connect(self._link_established)
        self._connected_signal.connect(self._connected)
        self._disconnected_signal.connect(self._disconnected)
        self._update.connect(self.printText)

        self._helper.cf.console.receivedChar.add_callback(self._update.emit)
        self._helper.cf.connected.add_callback(self._connected_signal.emit)
        self._helper.cf.link_established.add_callback(self._link_established_signal.emit)
        self._helper.cf.disconnected.add_callback(
            self._disconnected_signal.emit)

        self._clearButton.clicked.connect(self.clear)
        self._dumpSystemLoadButton.clicked.connect(
            lambda enabled:
            self._helper.cf.param.set_value("system.taskDump", '1'))
        self._dumpAssertInformation.clicked.connect(
            lambda enabled:
            self._helper.cf.param.set_value_raw("system.assertInfo", 0x08, 1))
        self._propellerTestButton.clicked.connect(
            lambda enabled:
            self._helper.cf.param.set_value("health.startPropTest", '1'))
        self._batteryTestButton.clicked.connect(
            lambda enabled:
            self._helper.cf.param.set_value("health.startBatTest", '1'))
        self._storageStatsButton.clicked.connect(
            lambda enabled:
            self._helper.cf.param.set_value("system.storageStats", '1'))

        # Create Motor Sequence widgets programmatically
        self._motorSeqGroup = QtWidgets.QGroupBox("Motor Sequence Test")
        group_layout = QtWidgets.QVBoxLayout()

        self._motorSequenceButton = QtWidgets.QPushButton("Motor sequence test")
        self._motorSequenceButton.setEnabled(False)  # Disabled until connected
        self._motorSequenceButton.setToolTip(
            "Test motors 1 to 4 sequentially for the given duration.\n"
            "WARNING: Remove propellers or secure drone first!")
        self._motorSequenceButton.clicked.connect(self._toggle_motor_sequence)

        duration_layout = QtWidgets.QHBoxLayout()
        self._durationLabel = QtWidgets.QLabel("Duration (s):")
        self._motorSeqDuration = QtWidgets.QDoubleSpinBox()
        self._motorSeqDuration.setRange(0.5, 30.0)
        self._motorSeqDuration.setValue(3.0)
        self._motorSeqDuration.setSingleStep(0.5)
        self._motorSeqDuration.setEnabled(False)  # Disabled until connected

        duration_layout.addWidget(self._durationLabel)
        duration_layout.addWidget(self._motorSeqDuration)

        group_layout.addWidget(self._motorSequenceButton)
        group_layout.addLayout(duration_layout)
        self._motorSeqGroup.setLayout(group_layout)

        # Create Manual Motor Control widgets programmatically
        self._manualMotorGroup = QtWidgets.QGroupBox("Manual Motor Control")
        manual_layout = QtWidgets.QVBoxLayout()

        self._manualMotorSelect = QtWidgets.QComboBox()
        self._manualMotorSelect.addItems([
            "Motor 1 (Front-Right)",
            "Motor 2 (Back-Right)",
            "Motor 3 (Back-Left)",
            "Motor 4 (Front-Left)",
            "All Motors"
        ])
        self._manualMotorSelect.setEnabled(False)

        speed_layout = QtWidgets.QHBoxLayout()
        self._manualSpeedLabel = QtWidgets.QLabel("Speed:")
        self._manualSpeedSlider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self._manualSpeedSlider.setRange(0, 50)
        self._manualSpeedSlider.setValue(10)  # default 10%
        self._manualSpeedSlider.setEnabled(False)

        self._manualSpeedSpin = QtWidgets.QSpinBox()
        self._manualSpeedSpin.setRange(0, 50)
        self._manualSpeedSpin.setValue(10)
        self._manualSpeedSpin.setEnabled(False)

        # Synchronize Slider and SpinBox
        self._manualSpeedSlider.valueChanged.connect(self._manualSpeedSpin.setValue)
        self._manualSpeedSpin.valueChanged.connect(self._manualSpeedSlider.setValue)

        # Update speed dynamically while running
        self._manualSpeedSlider.valueChanged.connect(self._manual_speed_updated)

        speed_layout.addWidget(self._manualSpeedLabel)
        speed_layout.addWidget(self._manualSpeedSlider)
        speed_layout.addWidget(self._manualSpeedSpin)

        # Manual duration option
        manual_dur_layout = QtWidgets.QHBoxLayout()
        self._manualUseDuration = QtWidgets.QCheckBox("Use duration (s):")
        self._manualUseDuration.setEnabled(False)
        self._manualDurationSpin = QtWidgets.QDoubleSpinBox()
        self._manualDurationSpin.setRange(0.5, 60.0)
        self._manualDurationSpin.setValue(3.0)
        self._manualDurationSpin.setSingleStep(0.5)
        self._manualDurationSpin.setEnabled(False)

        # Enable/disable duration spinbox on checkbox click
        self._manualUseDuration.toggled.connect(self._manualDurationSpin.setEnabled)

        manual_dur_layout.addWidget(self._manualUseDuration)
        manual_dur_layout.addWidget(self._manualDurationSpin)

        self._manualStartButton = QtWidgets.QPushButton("Start manual test")
        self._manualStartButton.setEnabled(False)
        self._manualStartButton.setToolTip(
            "Manually spin selected motor(s) at the set speed.\n"
            "WARNING: Remove propellers or secure drone first!")
        self._manualStartButton.clicked.connect(self._toggle_manual_motor)

        manual_layout.addWidget(QtWidgets.QLabel("Select Motor:"))
        manual_layout.addWidget(self._manualMotorSelect)
        manual_layout.addLayout(speed_layout)
        manual_layout.addLayout(manual_dur_layout)
        manual_layout.addWidget(self._manualStartButton)
        self._manualMotorGroup.setLayout(manual_layout)

        # Create Reboot Button
        self._rebootButton = QtWidgets.QPushButton("Reboot drone")
        self._rebootButton.setEnabled(False)
        self._rebootButton.setToolTip("Reboots the Crazyflie drone and disconnects.")
        self._rebootButton.clicked.connect(self._reboot_copter)
        self.verticalLayout.insertWidget(6, self._rebootButton)

        # Insert both group boxes into the vertical layout before the spacer
        self.verticalLayout.insertWidget(self.verticalLayout.count() - 1, self._motorSeqGroup)
        self.verticalLayout.insertWidget(self.verticalLayout.count() - 1, self._manualMotorGroup)

    def printText(self, text):
        # Make sure we get printouts from the Crazyflie into the log (such as
        # build version and test ok/fail)
        logger.debug("[%s]", text)
        scrollbar = self.console.verticalScrollBar()
        prev_scroll = scrollbar.value()
        prev_cursor = self.console.textCursor()
        was_maximum = prev_scroll == scrollbar.maximum()

        self.console.moveCursor(QTextCursor.MoveOperation.End)
        self.console.insertPlainText(text)

        self.console.setTextCursor(prev_cursor)

        if was_maximum and not prev_cursor.hasSelection():
            scrollbar.setValue(scrollbar.maximum())
        else:
            scrollbar.setValue(prev_scroll)

    def clear(self):
        self.console.clear()

    def _toggle_motor_sequence(self):
        if self._seq_is_running:
            self._stop_motor_sequence()
            self.printText(">>> Motor Sequence Test Stopped by User <<<\n")
        else:
            self._start_motor_sequence()

    def _start_motor_sequence(self):
        if not self._isConnected:
            return

        if not self._verify_motor_parameters():
            self.printText("Error: 'motorPowerSet' parameter group not found in firmware TOC!\n")
            self.printText("Please ensure your Crazyflie firmware has motorPowerSet enabled.\n")
            return

        self._seq_is_running = True
        self._seq_step_duration = self._motorSeqDuration.value()
        self._seq_current_motor = 1
        self._seq_time_remaining = self._seq_step_duration

        self._set_buttons_enabled(False)
        self._motorSequenceButton.setEnabled(True)  # Keep this button enabled so we can stop it!
        self._motorSequenceButton.setText(f"Stop test ({self._seq_time_remaining:.1f}s)")

        self.printText("\n>>> Starting Motor Sequence Test <<<\n")
        self.printText("WARNING: Make sure propellers are REMOVED or drone is SECURED!\n")
        self.printText(f"Configured duration per motor: {self._seq_step_duration}s\n")

        try:
            self._helper.cf.param.set_value("motorPowerSet.enable", '1')
            self._apply_motor_powers()
            self._seq_timer.start(100)  # tick every 100ms
        except Exception as e:
            self.printText(f"Error starting motor sequence: {str(e)}\n")
            self._stop_motor_sequence()

    def _apply_motor_powers(self):
        m1 = 20000 if self._seq_current_motor == 1 else 0
        m2 = 20000 if self._seq_current_motor == 2 else 0
        m3 = 20000 if self._seq_current_motor == 3 else 0
        m4 = 20000 if self._seq_current_motor == 4 else 0

        self.printText(f"Spinning Motor {self._seq_current_motor}...\n")

        try:
            self._helper.cf.param.set_value("motorPowerSet.m1", str(m1))
            self._helper.cf.param.set_value("motorPowerSet.m2", str(m2))
            self._helper.cf.param.set_value("motorPowerSet.m3", str(m3))
            self._helper.cf.param.set_value("motorPowerSet.m4", str(m4))
        except Exception as e:
            self.printText(f"Failed to set motor values: {str(e)}\n")

    def _motor_seq_tick(self):
        if not self._seq_is_running:
            return

        self._seq_time_remaining -= 0.1
        if self._seq_time_remaining <= 0.05:  # small float offset check
            self._seq_current_motor += 1
            if self._seq_current_motor > 4:
                self._stop_motor_sequence()
                self.printText(">>> Motor Sequence Test Complete <<<\n")
            else:
                self._seq_time_remaining = self._seq_step_duration
                self._apply_motor_powers()
                self._motorSequenceButton.setText(f"Stop test ({self._seq_time_remaining:.1f}s)")
        else:
            self._motorSequenceButton.setText(f"Stop test ({self._seq_time_remaining:.1f}s)")

    def _stop_motor_sequence(self):
        self._seq_timer.stop()
        self._seq_is_running = False

        if self._isConnected and self._verify_motor_parameters():
            try:
                self._helper.cf.param.set_value("motorPowerSet.m1", "0")
                self._helper.cf.param.set_value("motorPowerSet.m2", "0")
                self._helper.cf.param.set_value("motorPowerSet.m3", "0")
                self._helper.cf.param.set_value("motorPowerSet.m4", "0")
                self._helper.cf.param.set_value("motorPowerSet.enable", "0")
            except Exception as e:
                self.printText(f"Error resetting motor override parameters: {str(e)}\n")

        self._motorSequenceButton.setText("Motor sequence test")
        if self._isConnected:
            self._set_buttons_enabled(True)
        else:
            self._set_buttons_enabled(False)

    def _toggle_manual_motor(self):
        if self._manual_is_running:
            self._stop_manual_motor()
            self.printText(">>> Manual Motor Test Stopped <<<\n")
        else:
            self._start_manual_motor()

    def _start_manual_motor(self):
        if not self._isConnected:
            return

        if not self._verify_motor_parameters():
            self.printText("Error: 'motorPowerSet' parameter group not found in firmware TOC!\n")
            self.printText("Please ensure your Crazyflie firmware has motorPowerSet enabled.\n")
            return

        self._manual_is_running = True
        self._set_buttons_enabled(False)
        self._manualStartButton.setEnabled(True)  # Keep start/stop button active

        selected_idx = self._manualMotorSelect.currentIndex()
        motor_name = self._manualMotorSelect.currentText()
        speed_pct = self._manualSpeedSlider.value()

        if self._manualUseDuration.isChecked():
            self._manual_time_remaining = self._manualDurationSpin.value()
            self._manualStartButton.setText(f"Stop manual test ({self._manual_time_remaining:.1f}s)")
            self.printText(
                f"\n>>> Starting Manual Motor Test: {motor_name} at {speed_pct}% "
                f"for {self._manual_time_remaining}s <<<\n")
            self._manual_timer.start(100)
        else:
            self._manualStartButton.setText("Stop manual test")
            self.printText(f"\n>>> Starting Manual Motor Test: {motor_name} at {speed_pct}% (Continuous) <<<\n")

        self._manualSpeedSlider.setEnabled(True)  # Allow adjusting speed while running
        self._manualSpeedSpin.setEnabled(True)

        try:
            # Enable manual control override
            # 1: manual override individual, 2: set m1 to all motors
            enable_val = '2' if selected_idx == 4 else '1'
            self._helper.cf.param.set_value("motorPowerSet.enable", enable_val)
            self._apply_manual_motor_power()
        except Exception as e:
            self.printText(f"Error starting manual motor control: {str(e)}\n")
            self._stop_manual_motor()

    def _apply_manual_motor_power(self):
        if not self._manual_is_running:
            return

        selected_idx = self._manualMotorSelect.currentIndex()
        speed_pct = self._manualSpeedSlider.value()
        # Cap speed at 50% for safety, map 0-50% to 0-32767 PWM
        pwm_val = int((speed_pct / 100.0) * 65535)

        m1 = pwm_val if (selected_idx == 0 or selected_idx == 4) else 0
        m2 = pwm_val if selected_idx == 1 else 0
        m3 = pwm_val if selected_idx == 2 else 0
        m4 = pwm_val if selected_idx == 3 else 0

        try:
            self._helper.cf.param.set_value("motorPowerSet.m1", str(m1))
            # If all motors (enable=2), we only need to write m1 which updates all motors.
            # But writing others to 0 is safe anyway.
            if selected_idx != 4:
                self._helper.cf.param.set_value("motorPowerSet.m2", str(m2))
                self._helper.cf.param.set_value("motorPowerSet.m3", str(m3))
                self._helper.cf.param.set_value("motorPowerSet.m4", str(m4))
        except Exception as e:
            self.printText(f"Failed to set manual motor power: {str(e)}\n")

    def _manual_speed_updated(self, val):
        if self._manual_is_running:
            # Dynamically update the motor speed while running
            self._apply_manual_motor_power()

    def _manual_timer_tick(self):
        if not self._manual_is_running:
            return

        self._manual_time_remaining -= 0.1
        if self._manual_time_remaining <= 0.05:
            self._stop_manual_motor()
            self.printText(">>> Manual Motor Test Duration Elapsed <<<\n")
        else:
            self._manualStartButton.setText(f"Stop manual test ({self._manual_time_remaining:.1f}s)")

    def _stop_manual_motor(self):
        self._manual_timer.stop()
        self._manual_is_running = False
        self._manualStartButton.setText("Start manual test")

        if self._isConnected and self._verify_motor_parameters():
            try:
                self._helper.cf.param.set_value("motorPowerSet.m1", "0")
                self._helper.cf.param.set_value("motorPowerSet.m2", "0")
                self._helper.cf.param.set_value("motorPowerSet.m3", "0")
                self._helper.cf.param.set_value("motorPowerSet.m4", "0")
                self._helper.cf.param.set_value("motorPowerSet.enable", "0")
            except Exception:
                pass  # ignore errors on cleanup if connection was lost

        if self._isConnected:
            self._set_buttons_enabled(True)
        else:
            self._set_buttons_enabled(False)

    def _verify_motor_parameters(self):
        toc = self._helper.cf.param.toc
        if not toc:
            return False
        return (toc.get_element_by_complete_name("motorPowerSet.enable") is not None and
                toc.get_element_by_complete_name("motorPowerSet.m1") is not None)

    def _reboot_copter(self):
        if not self._isConnected:
            return
        link_uri = self._helper.cf.link_uri
        self.printText(f"\n>>> Sending Reboot Command to Crazyflie at {link_uri}... <<<\n")
        try:
            self._helper.cf.close_link()
            QtCore.QThread.msleep(100)
            from cflib.utils.power_switch import PowerSwitch
            ps = PowerSwitch(link_uri)
            ps.reboot_to_fw()
            ps.close()
            self.printText("Reboot command sent successfully!\n")
        except Exception as e:
            self.printText(f"Reboot failed: {str(e)}\n")

    def _set_buttons_enabled(self, enabled):
        self._dumpSystemLoadButton.setEnabled(enabled)
        self._dumpAssertInformation.setEnabled(enabled and self._isConnected)
        self._propellerTestButton.setEnabled(enabled)
        self._batteryTestButton.setEnabled(enabled)
        self._storageStatsButton.setEnabled(enabled)
        self._rebootButton.setEnabled(enabled)

        # Sequence test widgets
        self._motorSequenceButton.setEnabled(enabled)
        self._motorSeqDuration.setEnabled(enabled)

        # Manual test widgets
        self._manualMotorSelect.setEnabled(enabled)
        self._manualSpeedSlider.setEnabled(enabled)
        self._manualSpeedSpin.setEnabled(enabled)
        self._manualUseDuration.setEnabled(enabled)
        self._manualDurationSpin.setEnabled(enabled and self._manualUseDuration.isChecked())
        self._manualStartButton.setEnabled(enabled)

    def _connected(self, link_uri):
        """Callback when the Crazyflie has been connected"""
        self._isConnected = True
        self._set_buttons_enabled(True)

    def _disconnected(self, link_uri):
        """Callback for when the Crazyflie has been disconnected"""
        self._isConnected = False
        self._stop_motor_sequence()
        self._stop_manual_motor()
        self._set_buttons_enabled(False)

    def _link_established(self, link_uri):
        """Callback when the first packet on a new link is received"""
        # Enable the assert dump button as early as possible. After an assert we will never get the connected() cb.
        self._dumpAssertInformation.setEnabled(True)
