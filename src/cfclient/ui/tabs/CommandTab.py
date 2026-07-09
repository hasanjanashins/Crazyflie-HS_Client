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
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA
#  02110-1301, USA.

"""
A tab specifically for Command Based Flight Control and Choreography Patterns.
"""

import logging
from enum import Enum
from PyQt6 import QtWidgets, QtCore
from PyQt6.QtCore import pyqtSignal, QTimer
from PyQt6.QtWidgets import (QGroupBox, QPushButton, QGridLayout, QVBoxLayout,
                             QHBoxLayout, QLabel, QComboBox, QMessageBox)

from cflib.crazyflie.log import LogConfig
from cfclient.ui.tab_toolbox import TabToolbox
from cfclient.utils.input import JoystickReader

logger = logging.getLogger(__name__)

class CommanderAction(Enum):
    TAKE_OFF = 1
    LAND = 2
    LEFT = 3
    RIGHT = 4
    FORWARD = 5
    BACK = 6
    UP = 7
    DOWN = 8
    HOVER = 9

class CommandTab(TabToolbox):
    _connected_signal = pyqtSignal(str)
    _disconnected_signal = pyqtSignal(str)
    _log_data_signal = pyqtSignal(int, object, object)
    _all_params_updated_signal = pyqtSignal()
    
    def __init__(self, helper):
        super(CommandTab, self).__init__(helper, 'Command Flight')
        self._isConnected = False
        self._can_fly_deprecated = 0
        self._supervisor_info_bitfield = 0
        self._choreography_running = False
        self._choreography_steps = []
        self._choreography_idx = 0
        self._log_conf = None

        self._land_disarm_timer = QTimer(self)
        self._land_disarm_timer.setSingleShot(True)
        self._land_disarm_timer.timeout.connect(self._auto_disarm_after_landing)

        # Programmatic UI Layout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        self.commanderBox = QGroupBox("Command Based Flight Control")
        self.commanderBox.setEnabled(False)
        box_layout = QGridLayout()
        self.commanderBox.setLayout(box_layout)
        
        self.commanderTakeOffButton = QPushButton("Take off")
        self.commanderHoverButton = QPushButton("Hover")
        self.commanderLandButton = QPushButton("Land")
        
        self.commanderLeftButton = QPushButton("←")
        self.commanderRightButton = QPushButton("→")
        self.commanderForwardButton = QPushButton("↑")
        self.commanderBackButton = QPushButton("↓")
        self.commanderUpButton = QPushButton("Up")
        self.commanderDownButton = QPushButton("Down")
        
        # Set max sizes for grid arrows
        for btn in [self.commanderLeftButton, self.commanderRightButton, 
                    self.commanderForwardButton, self.commanderBackButton]:
            btn.setMaximumSize(QtCore.QSize(40, 40))
            
        # Directional Grid Layout
        arrow_layout = QGridLayout()
        arrow_layout.addWidget(self.commanderForwardButton, 0, 1)
        arrow_layout.addWidget(self.commanderLeftButton, 1, 0)
        arrow_layout.addWidget(self.commanderRightButton, 1, 2)
        arrow_layout.addWidget(self.commanderBackButton, 2, 1)
        
        box_layout.addWidget(self.commanderTakeOffButton, 0, 0)
        box_layout.addWidget(self.commanderHoverButton, 1, 0)
        box_layout.addWidget(self.commanderLandButton, 2, 0)
        box_layout.addLayout(arrow_layout, 0, 1, 3, 1)
        
        box_layout.addWidget(self.commanderUpButton, 3, 0)
        box_layout.addWidget(self.commanderDownButton, 3, 1)
        
        # Choreography UI
        self.choreoLabel = QLabel("Choreography (pattern in air):")
        self.choreoCombo = QComboBox()
        self.choreoCombo.addItems(["Circle (O)", "Figure 8", "Letter S", "Letter A", "Number 3"])
        self.choreoStartButton = QPushButton("Start Pattern")
        
        box_layout.addWidget(self.choreoLabel, 4, 0, 1, 2)
        box_layout.addWidget(self.choreoCombo, 5, 0, 1, 2)
        box_layout.addWidget(self.choreoStartButton, 6, 0, 1, 2)
        
        main_layout.addWidget(self.commanderBox)
        main_layout.addStretch()

        # Connect button click slots
        self.commanderTakeOffButton.clicked.connect(lambda: self._flight_command(CommanderAction.TAKE_OFF))
        self.commanderHoverButton.clicked.connect(lambda: self._flight_command(CommanderAction.HOVER))
        self.commanderLandButton.clicked.connect(lambda: self._flight_command(CommanderAction.LAND))
        self.commanderLeftButton.clicked.connect(lambda: self._flight_command(CommanderAction.LEFT))
        self.commanderRightButton.clicked.connect(lambda: self._flight_command(CommanderAction.RIGHT))
        self.commanderForwardButton.clicked.connect(lambda: self._flight_command(CommanderAction.FORWARD))
        self.commanderBackButton.clicked.connect(lambda: self._flight_command(CommanderAction.BACK))
        self.commanderUpButton.clicked.connect(lambda: self._flight_command(CommanderAction.UP))
        self.commanderDownButton.clicked.connect(lambda: self._flight_command(CommanderAction.DOWN))
        self.choreoStartButton.clicked.connect(self._start_choreography_clicked)

        # Thread safety signals
        self._connected_signal.connect(self._connected)
        self._disconnected_signal.connect(self._disconnected)
        self._log_data_signal.connect(self._log_data_received)
        self._all_params_updated_signal.connect(self._all_params_updated)

        self._helper.cf.connected.add_callback(self._connected_signal.emit)
        self._helper.cf.disconnected.add_callback(self._disconnected_signal.emit)
        self._helper.cf.param.all_updated.add_callback(self._all_params_updated_signal.emit)

    def _is_legacy_firmware(self):
        if not self._isConnected:
            return True
        return self._helper.cf.platform.get_protocol_version() < 7

    def _is_armed(self):
        if not self._isConnected:
            return False
        if hasattr(self._helper.mainUI, 'loaded_tab_toolboxes'):
            flight_tab = self._helper.mainUI.loaded_tab_toolboxes.get('Flight Control')
            if flight_tab:
                return flight_tab._is_armed()
        if not self._is_legacy_firmware():
            return bool(self._supervisor_info_bitfield & 0x0002)
        try:
            return bool(int(self._helper.cf.param.values.get('system.arm', 0))) or \
                   bool(int(self._helper.cf.param.values.get('motorPowerSet.enable', 0)))
        except Exception:
            return False

    def _connected(self, link_uri):
        self._isConnected = True
        self._supervisor_info_bitfield = 0
        lg = LogConfig("CommandCanFly", 100)
        lg.add_variable("sys.canfly")
        if self._helper.cf.log.toc.get_element_by_complete_name("supervisor.info"):
            lg.add_variable("supervisor.info")
        try:
            self._helper.cf.log.add_config(lg)
            lg.data_received_cb.add_callback(self._log_data_signal.emit)
            lg.start()
            self._log_conf = lg
        except Exception as e:
            logger.warning("Could not start canfly log config: {}".format(e))
        self._update_flight_commander(True)

    def _disconnected(self, link_uri):
        self._isConnected = False
        self._can_fly_deprecated = 0
        self._supervisor_info_bitfield = 0
        self._choreography_running = False
        self._land_disarm_timer.stop()
        self.choreoStartButton.setText("Start Pattern")
        self.choreoCombo.setEnabled(True)
        self._update_flight_commander(False)

    def _log_data_received(self, timestamp, data, log_conf):
        updated = False
        if "sys.canfly" in data:
            if data["sys.canfly"] != self._can_fly_deprecated:
                self._can_fly_deprecated = data["sys.canfly"]
                updated = True
        if "supervisor.info" in data:
            self._supervisor_info_bitfield = data["supervisor.info"]
            updated = True
        if updated:
            self._update_flight_commander(self._isConnected)

    def _all_params_updated(self):
        self._update_flight_commander(self._isConnected)
        if self._isConnected:
            if self._helper.cf.param.toc and self._helper.cf.param.toc.get_element_by_complete_name("commander.enHighLevel"):
                self._helper.cf.param.set_value("commander.enHighLevel", "0")

    def _update_flight_commander(self, connected):
        self.commanderBox.setToolTip(str())
        if not connected:
            self.commanderBox.setEnabled(False)
            return

        if not self._is_armed():
            self.commanderBox.setEnabled(False)
            self.commanderBox.setToolTip('Drone must be armed to use Command Based Flight')
            return

        if self._can_fly_deprecated == 0:
            self.commanderBox.setEnabled(False)
            self.commanderBox.setToolTip('The Crazyflie reports that flight is not possible')
            return

        if not self._helper.cf.param.is_updated:
            self.commanderBox.setEnabled(False)
            return

        if JoystickReader().available_devices():
            self.commanderBox.setToolTip('Cannot use both a controller and Command Based Flight')
            self.commanderBox.setEnabled(False)
            return

        self.commanderBox.setEnabled(True)

    def _stop_idle_timer(self):
        if hasattr(self._helper, 'stop_idle_timer') and self._helper.stop_idle_timer:
            try:
                self._helper.stop_idle_timer()
            except Exception as e:
                logger.warning("Could not stop idle timer: {}".format(e))

    def _flight_command(self, action):
        self._land_disarm_timer.stop()
        if self._choreography_running:
            self._choreography_running = False
            self.choreoStartButton.setText("Start Pattern")
            self.choreoCombo.setEnabled(True)

        if not hasattr(self._helper.mainUI, 'loaded_tab_toolboxes'):
            return
        flight_tab = self._helper.mainUI.loaded_tab_toolboxes.get('Flight Control')
        if not flight_tab:
            return

        if action == CommanderAction.TAKE_OFF:
            flight_tab.takeoff_drone()
        elif action == CommanderAction.LAND:
            flight_tab.land_drone()
        elif action == CommanderAction.HOVER:
            flight_tab.hover_drone()
        elif action == CommanderAction.LEFT:
            flight_tab.move_left()
        elif action == CommanderAction.RIGHT:
            flight_tab.move_right()
        elif action == CommanderAction.FORWARD:
            flight_tab.move_forward()
        elif action == CommanderAction.BACK:
            flight_tab.move_back()
        elif action == CommanderAction.UP:
            flight_tab.move_up()
        elif action == CommanderAction.DOWN:
            flight_tab.move_down()

    def _start_choreography_clicked(self):
        self._stop_idle_timer()
        self._land_disarm_timer.stop()
        if self._choreography_running:
            self._choreography_running = False
            current_z = self._helper.pose_logger.position[2]
            move_vel = 0.5
            land_duration = max(0.5, current_z / move_vel)
            self._helper.cf.high_level_commander.land(0, land_duration)
            self.choreoStartButton.setText("Start Pattern")
            self.choreoCombo.setEnabled(True)
            duration_ms = int((land_duration + 1.5) * 1000)
            self._land_disarm_timer.start(duration_ms)
        else:
            self._choreography_running = True
            self.choreoStartButton.setText("Stop/Land Pattern")
            self.choreoCombo.setEnabled(False)
            self._start_choreography(self.choreoCombo.currentText())

    def _start_choreography(self, pattern_name):
        current_z = self._helper.pose_logger.position[2]
        self._helper.cf.param.set_value('commander.enHighLevel', '1')
        
        steps = []
        if current_z < 0.15:
            steps.append(('takeoff', (0.5, 1.5), 1.5))
            start_z = 0.5
        else:
            start_z = current_z
            
        if pattern_name == "Circle (O)":
            import math
            R = 0.4
            for i in range(1, 9):
                theta = 2.0 * math.pi * (i / 8.0)
                x = R * math.cos(theta) - R
                y = R * math.sin(theta)
                steps.append(('go_to', (x, y, start_z, 0, 1.0, False), 1.0))
        elif pattern_name == "Figure 8":
            import math
            for i in range(1, 9):
                t = 2.0 * math.pi * (i / 8.0)
                x = 0.5 * math.sin(t)
                y = 0.25 * math.sin(2.0 * t)
                steps.append(('go_to', (x, y, start_z, 0, 1.0, False), 1.0))
        elif pattern_name == "Letter S":
            steps.append(('go_to', (0.2, 0.2, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (0.0, 0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (-0.2, 0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (-0.2, 0.0, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.0, 0.0, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.2, 0.0, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.2, -0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.0, -0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (-0.2, -0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.0, 0.0, start_z, 0, 1.2, False), 1.2))
        elif pattern_name == "Letter A":
            steps.append(('go_to', (-0.2, -0.2, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (0.0, 0.2, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (0.2, -0.2, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (0.1, 0.0, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (-0.1, 0.0, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.0, 0.0, start_z, 0, 1.2, False), 1.2))
        elif pattern_name == "Number 3":
            steps.append(('go_to', (-0.2, 0.2, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (0.2, 0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.0, 0.0, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (0.2, -0.2, start_z, 0, 1.2, False), 1.2))
            steps.append(('go_to', (-0.2, -0.2, start_z, 0, 0.8, False), 0.8))
            steps.append(('go_to', (0.0, 0.0, start_z, 0, 1.2, False), 1.2))

        steps.append(('land', (0, 1.5), 1.5))
        self._choreography_steps = steps
        self._choreography_idx = 0
        self._run_next_choreography_step()

    def _run_next_choreography_step(self):
        if not self._isConnected or not self._choreography_running:
            self._choreography_running = False
            self.choreoStartButton.setText("Start Pattern")
            self.choreoCombo.setEnabled(True)
            return
            
        if self._choreography_idx >= len(self._choreography_steps):
            self._choreography_running = False
            self.choreoStartButton.setText("Start Pattern")
            self.choreoCombo.setEnabled(True)
            if hasattr(self._helper.mainUI, 'loaded_tab_toolboxes'):
                flight_tab = self._helper.mainUI.loaded_tab_toolboxes.get('Flight Control')
                if flight_tab:
                    flight_tab.disarm_drone()
            return
            
        action, args, duration = self._choreography_steps[self._choreography_idx]
        self._choreography_idx += 1
        
        if action == 'takeoff':
            height, duration_val = args
            self._helper.cf.high_level_commander.takeoff(height, duration_val)
        elif action == 'go_to':
            x, y, z, yaw, duration_val, relative = args
            self._helper.cf.high_level_commander.go_to(x, y, z, yaw, duration_val, relative)
        elif action == 'land':
            height, duration_val = args
            self._helper.cf.high_level_commander.land(height, duration_val)
            
        QTimer.singleShot(int(duration * 1000), self._run_next_choreography_step)

    def _auto_disarm_after_landing(self):
        logger.info("CommandTab: Landing completed, auto-disarming drone.")
        if hasattr(self._helper.mainUI, 'loaded_tab_toolboxes'):
            flight_tab = self._helper.mainUI.loaded_tab_toolboxes.get('Flight Control')
            if flight_tab:
                flight_tab.disarm_drone()
