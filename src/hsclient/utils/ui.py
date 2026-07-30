# -*- coding: utf-8 -*-
#
#  ,---------,       ____  _ __
#  |  ,-^-,  |      / __ )(_) /_______________ _____  ___
#  | (  O  ) |     / __  / / __/ ___/ ___/ __ `/_  / / _ \
#  | / ,--´  |    / /_/ / / /_/ /__/ /  / /_/ / / /_/  __/
#     +------`   /_____/_/\__/\___/_/   \__,_/ /___/\___/
#
#  Copyright (C) 2020-2023 Bitcraze AB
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

#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA  02110-1301, USA.

import os
from PyQt6.QtGui import QFont

import hsclient

__author__ = 'Bitcraze AB'
__all__ = ['UiUtils']

ICON_PATH = os.path.join(hsclient.module_path, 'ui', 'icons')


class UiUtils:

    COLOR_GREEN = '#7cdb37'
    COLOR_BLUE = '#3399ff'
    COLOR_RED = '#cc0404'
    COLOR_NAVY_BLUE = '#23335D'
    COLOR_NAVY_LIGHT_BLUE = '#3c4869'
    COLOR_LIGHT_GRAY = '#C8C8C8'
    COLOR_LIGHT_GRAY2 = '#A3A3A3'
    COLOR_HACKER_BLACK = '#0A0B0B'
    COLOR_HACKER_GREEN = '#00FF2F'

    COLOR_DARK_BG = '#1e1e2e'
    COLOR_DARK_CARD = '#252538'
    COLOR_ACCENT = '#89b4fa'
    COLOR_ACCENT_HOVER = '#b4befe'
    COLOR_TEXT = '#cdd6f4'
    COLOR_MUTED_TEXT = '#a6adc8'
    COLOR_BUTTON_BG = '#313244'
    COLOR_BUTTON_HOVER = '#45475a'
    COLOR_BORDER = '#313244'

    COLOR_CYBER_BG = '#0b0e14'
    COLOR_CYBER_CARD = '#121824'
    COLOR_CYBER_CYAN = '#00f0ff'
    COLOR_CYBER_CYAN_GLOW = '#00a3cc'
    COLOR_CYBER_PINK = '#ff007f'
    COLOR_CYBER_PINK_HOVER = '#ff3399'
    COLOR_CYBER_TEXT = '#e6f1ff'
    COLOR_CYBER_MUTED = '#7088a8'
    COLOR_CYBER_BORDER = '#1b263b'
    COLOR_CYBER_BORDER_ACTIVE = '#00f0ff'
    COLOR_CYBER_BUTTON = '#162032'
    COLOR_CYBER_BUTTON_HOVER = '#20304a'

    FONT = QFont('Palantino')

    THEMES = ['Default', 'Navy blue', 'Hacker', 'Sleek Dark', 'Cyberpunk']

    # Note: progress bar styling is required for all themes to make the bars
    # wider on OSX (default is very thin) and display the text in the bar.
    # In general terms, when styling something, do check on all OSes, it
    # rarely looks the same.

    _THEME_DEFAULT = """
            QProgressBar {
                border: 1px solid gray;
                border-radius: 2px;
                text-align: center;
            }

            QProgressBar::chunk {
                border-radius: 2px;
                background-color: """ + COLOR_BLUE + """;
            }
    """

    _THEME_HACKER = """
            QApplication {
                font: Palantino;
            }

            QProgressBar {
                border: 1px solid gray;
                border-radius: 2px;
                background-color: white;
                text-align: center;
            }

            QProgressBar::chunk {
                border-radius: 2px;
                background-color: """ + COLOR_GREEN + """;
            }

            QWidget {
                background-color: """ + COLOR_HACKER_BLACK + """;
                color: white;
            }

            QPushButton {
                background-color: """ + COLOR_HACKER_BLACK + """;
                color: """ + COLOR_HACKER_GREEN + """;
                border: 1px solid gray;
            }

            QPushButton:hover {
                background-color: """ + COLOR_LIGHT_GRAY + """;
            }

            QComboBox, QAbstractSpinBox, QAbstractSpinBox::Dropdown, QSpinBox {
                background-color: white;
                color: """ + COLOR_HACKER_BLACK + """;
            }

            QComboBox:disabled,
            QAbstractSpinBox:disabled,
            QSpinBox:disabled,
            QAbstractButton:disabled {
                color: gray;
            }

            QLineEdit {
                border-style: outset;
                border-width: 2px;
                border-radius: 10px;
                border-color: white;
                background-color: white;
                color: """ + COLOR_HACKER_BLACK + """;
                margin: 3px;
                border-radius: 2px;
            }

            QMenu::item:selected {
                background-color: """ + COLOR_LIGHT_GRAY + """;
            }

            QTabWidget {
                border: 3px solid white;
            }

            QCheckBox::indicator {
                border: 1px solid white;
                background: """ + COLOR_HACKER_BLACK + """;
            }

            QCheckBox::indicator:checked {
                image: url(""" + ICON_PATH + '/checkmark_white.png' + """);
            }

            QComboBox {
                selection-background-color: white;
                selection-color: """ + COLOR_HACKER_GREEN + """;
                color: """ + COLOR_HACKER_GREEN + """;
                background-color: """ + COLOR_HACKER_BLACK + """;
                border: 1px solid white;
            }

            QComboBox, QAbstractItemView {
                color: """ + COLOR_HACKER_GREEN + """;
                background-color: """ + COLOR_HACKER_BLACK + """;
            }

            .QSlider {
                min-width: 100px;
                max-width: 100px;
            }

            .QSlider::groove:vertical {
                border: 1px solid white;
                width: 10px;
            }

            .QSlider::handle:vertical {
                background: """ + COLOR_GREEN + """;
                border: 5px solid #B5E61D;
                height: 5px;
                border-radius: 30px;
            }

            QTreeView, QTextEdit {
                border-style: outset;
                border-width: 1px;
                border-color: """ + COLOR_LIGHT_GRAY2 + """;
            }

            QTabBar::tab {
                background-color: """ + COLOR_HACKER_BLACK + """;
            }

            QTabBar::tab:hover {
                background-color: """ + COLOR_LIGHT_GRAY + """;
            }

            QTabBar::tab:selected {
                background-color: """ + COLOR_LIGHT_GRAY2 + """;
            }
        """

    _THEME_NAVY = """
            QProgressBar {
                border: 1px solid gray;
                border-radius: 2px;
                background-color: white;
                text-align: center;
            }

            QProgressBar::chunk {
                border-radius: 2px;
                background-color: """ + COLOR_GREEN + """;
            }

            QWidget {
                background-color: """ + COLOR_NAVY_BLUE + """;
                color: white;
            }

            QPushButton {
                background-color: white;
                color: black;
            }

            QPushButton:hover {
                background-color: """ + COLOR_LIGHT_GRAY + """;
            }

            QComboBox, QAbstractSpinBox, QSpinBox {
                background-color: white;
                color: black;
            }

            QComboBox:disabled,
            QAbstractSpinBox:disabled,
            QSpinBox:disabled,
            QAbstractButton:disabled {
                color: gray;
            }

            QLineEdit, QAbstractScrollArea {
                background-color: white;
                color: black;
                border: 1px solid gray;
                margin: 3px;
                border-radius: 2px;
            }

            QMenu::item:selected {
                background-color: """ + COLOR_LIGHT_GRAY + """;
            }

            QTabWidget {
                border: 3px solid white;
            }

            QCheckBox::indicator {
                border: 1px solid white;
                background-color: """ + COLOR_NAVY_BLUE + """;
            }

            QCheckBox::indicator:checked {
                image: url(""" + ICON_PATH + '/checkmark_white.png' + """);
            }

            .QSlider {
                min-width: 100px;
                max-width: 100px;
            }

            QComboBox {
                selection-background-color: """ + COLOR_NAVY_BLUE + """;
                selection-color: white;
                color: black;
            }

            QComboBox, QAbstractItemView {
                color: black;
                background-color: white;
            }

            .QSlider::groove:vertical {
                border: 1px solid white;
                width: 10px;
            }

            .QSlider::handle:vertical {
                background: """ + COLOR_GREEN + """;
                border: 5px solid #B5E61D;
                height: 5px;
                border-radius: 30px;
            }

            QTabBar::tab {
                background-color: """ + COLOR_NAVY_LIGHT_BLUE + """;
            }

            QTabBar::tab:hover {
                background-color: """ + COLOR_LIGHT_GRAY + """;
            }

            QTabBar::tab:selected {
                background-color: """ + COLOR_LIGHT_GRAY2 + """;
            }

            QHeaderView {
                background-color: """ + COLOR_NAVY_LIGHT_BLUE + """;
                border-color: """ + COLOR_NAVY_LIGHT_BLUE + """;
                border-width: 0px;
                color: white;
            }

        """

    _THEME_SLEEK_DARK = """
            QProgressBar {
                border: 1px solid """ + COLOR_BORDER + """;
                border-radius: 4px;
                text-align: center;
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_TEXT + """;
            }

            QProgressBar::chunk {
                border-radius: 4px;
                background-color: """ + COLOR_ACCENT + """;
            }

            QWidget {
                background-color: """ + COLOR_DARK_BG + """;
                color: """ + COLOR_TEXT + """;
            }

            QMainWindow, QDialog {
                background-color: """ + COLOR_DARK_BG + """;
            }

            QMenuBar, QMenuBar::item {
                background-color: """ + COLOR_DARK_BG + """;
                color: """ + COLOR_TEXT + """;
            }

            QMenu {
                background-color: """ + COLOR_DARK_BG + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
            }

            QMenu::item:selected {
                background-color: """ + COLOR_BUTTON_HOVER + """;
                color: """ + COLOR_TEXT + """;
            }

            QPushButton {
                background-color: """ + COLOR_BUTTON_BG + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: """ + COLOR_BUTTON_HOVER + """;
                border-color: """ + COLOR_ACCENT + """;
            }

            QPushButton:pressed {
                background-color: """ + COLOR_DARK_CARD + """;
            }

            QPushButton:disabled {
                background-color: #181825;
                color: #585b70;
                border-color: #181825;
            }

            QGroupBox {
                border: 1px solid """ + COLOR_BORDER + """;
                border-radius: 8px;
                margin-top: 12px;
                font-weight: bold;
                padding: 8px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: """ + COLOR_ACCENT + """;
            }

            QLineEdit, QTextEdit, QPlainTextEdit {
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                border-radius: 6px;
                padding: 4px 8px;
            }

            QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
                border: 1px solid """ + COLOR_ACCENT + """;
            }

            QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                border-radius: 6px;
                padding: 4px 8px;
            }

            QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                border: 1px solid """ + COLOR_ACCENT + """;
            }

            QComboBox::drop-down {
                border-left: 0px;
                width: 20px;
            }

            QComboBox QAbstractItemView {
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                selection-background-color: """ + COLOR_BUTTON_BG + """;
            }

            QHeaderView::section {
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                padding: 4px;
            }

            QTreeView, QListView, QTableView {
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                gridline-color: """ + COLOR_BORDER + """;
            }

            QScrollBar:vertical {
                background-color: """ + COLOR_DARK_BG + """;
                width: 12px;
                margin: 0px;
            }

            QScrollBar::handle:vertical {
                background-color: """ + COLOR_BUTTON_BG + """;
                min-height: 20px;
                border-radius: 6px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: """ + COLOR_BUTTON_HOVER + """;
            }

            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QScrollBar:horizontal {
                background-color: """ + COLOR_DARK_BG + """;
                height: 12px;
                margin: 0px;
            }

            QScrollBar::handle:horizontal {
                background-color: """ + COLOR_BUTTON_BG + """;
                min-width: 20px;
                border-radius: 6px;
            }

            QScrollBar::handle:horizontal:hover {
                background-color: """ + COLOR_BUTTON_HOVER + """;
            }

            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0px;
            }

            QCheckBox::indicator, QRadioButton::indicator {
                border: 1px solid """ + COLOR_BORDER + """;
                border-radius: 3px;
                background-color: """ + COLOR_DARK_CARD + """;
                width: 14px;
                height: 14px;
            }

            QCheckBox::indicator:checked, QRadioButton::indicator:checked {
                background-color: """ + COLOR_ACCENT + """;
                border-color: """ + COLOR_ACCENT + """;
            }

            QCheckBox::indicator:checked {
                image: url(""" + ICON_PATH + '/checkmark_white.png' + """);
            }

            QSlider::groove:horizontal {
                height: 6px;
                background-color: """ + COLOR_DARK_CARD + """;
                border-radius: 3px;
            }

            QSlider::handle:horizontal {
                background: """ + COLOR_ACCENT + """;
                width: 16px;
                height: 16px;
                margin: -5px 0;
                border-radius: 8px;
            }

            QSlider::handle:horizontal:hover {
                background: """ + COLOR_ACCENT_HOVER + """;
            }

            QTabBar::pane {
                border: 1px solid """ + COLOR_BORDER + """;
                background-color: """ + COLOR_DARK_BG + """;
            }

            QTabBar::tab {
                background-color: """ + COLOR_DARK_CARD + """;
                color: """ + COLOR_MUTED_TEXT + """;
                border: 1px solid """ + COLOR_BORDER + """;
                padding: 6px 16px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }

            QTabBar::tab:selected {
                background-color: """ + COLOR_DARK_BG + """;
                color: """ + COLOR_TEXT + """;
                border-bottom-color: """ + COLOR_DARK_BG + """;
                font-weight: bold;
            }

            QTabBar::tab:hover {
                background-color: """ + COLOR_BUTTON_HOVER + """;
                color: """ + COLOR_TEXT + """;
            }
        """

    _THEME_CYBERPUNK = """
            QProgressBar {
                border: 1px solid """ + COLOR_CYBER_BORDER_ACTIVE + """;
                border-radius: 4px;
                text-align: center;
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_CYAN + """;
                font-weight: bold;
            }

            QProgressBar::chunk {
                border-radius: 3px;
                background-color: """ + COLOR_CYBER_CYAN + """;
            }

            QWidget {
                background-color: """ + COLOR_CYBER_BG + """;
                color: """ + COLOR_CYBER_TEXT + """;
            }

            QMainWindow, QDialog {
                background-color: """ + COLOR_CYBER_BG + """;
            }

            QMenuBar, QMenuBar::item {
                background-color: """ + COLOR_CYBER_BG + """;
                color: """ + COLOR_CYBER_CYAN + """;
                font-weight: bold;
            }

            QMenuBar::item:selected {
                background-color: """ + COLOR_CYBER_BUTTON_HOVER + """;
                color: """ + COLOR_CYBER_PINK + """;
            }

            QMenu {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_TEXT + """;
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
            }

            QMenu::item:selected {
                background-color: """ + COLOR_CYBER_PINK + """;
                color: #ffffff;
            }

            QPushButton {
                background-color: """ + COLOR_CYBER_BUTTON + """;
                color: """ + COLOR_CYBER_CYAN + """;
                border: 1px solid """ + COLOR_CYBER_BORDER_ACTIVE + """;
                border-radius: 5px;
                padding: 6px 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: """ + COLOR_CYBER_BUTTON_HOVER + """;
                color: #ffffff;
                border: 1px solid """ + COLOR_CYBER_PINK + """;
            }

            QPushButton:pressed {
                background-color: """ + COLOR_CYBER_PINK + """;
                color: #ffffff;
            }

            QPushButton:disabled {
                background-color: #0e131d;
                color: """ + COLOR_CYBER_MUTED + """;
                border-color: """ + COLOR_CYBER_BORDER + """;
            }

            QGroupBox {
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                border-radius: 6px;
                margin-top: 12px;
                font-weight: bold;
                padding: 8px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: """ + COLOR_CYBER_PINK + """;
            }

            QLineEdit, QTextEdit, QPlainTextEdit {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_CYAN + """;
                border: 1px solid """ + COLOR_CYBER_BORDER + """;
                border-radius: 4px;
                padding: 4px 8px;
            }

            QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
            }

            QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_TEXT + """;
                border: 1px solid """ + COLOR_CYBER_BORDER + """;
                border-radius: 4px;
                padding: 4px 8px;
            }

            QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
            }

            QComboBox QAbstractItemView {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_TEXT + """;
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                selection-background-color: """ + COLOR_CYBER_PINK + """;
                selection-color: #ffffff;
            }

            QHeaderView::section {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_CYAN + """;
                border: 1px solid """ + COLOR_CYBER_BORDER + """;
                padding: 4px;
                font-weight: bold;
            }

            QTreeView, QListView, QTableView {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_TEXT + """;
                border: 1px solid """ + COLOR_CYBER_BORDER + """;
                gridline-color: """ + COLOR_CYBER_BORDER + """;
            }

            QScrollBar:vertical {
                background-color: """ + COLOR_CYBER_BG + """;
                width: 12px;
                margin: 0px;
            }

            QScrollBar::handle:vertical {
                background-color: """ + COLOR_CYBER_BUTTON + """;
                min-height: 20px;
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: """ + COLOR_CYBER_PINK + """;
            }

            QScrollBar:horizontal {
                background-color: """ + COLOR_CYBER_BG + """;
                height: 12px;
                margin: 0px;
            }

            QScrollBar::handle:horizontal {
                background-color: """ + COLOR_CYBER_BUTTON + """;
                min-width: 20px;
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                border-radius: 4px;
            }

            QScrollBar::handle:horizontal:hover {
                background-color: """ + COLOR_CYBER_PINK + """;
            }

            QCheckBox::indicator, QRadioButton::indicator {
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                border-radius: 3px;
                background-color: """ + COLOR_CYBER_CARD + """;
                width: 14px;
                height: 14px;
            }

            QCheckBox::indicator:checked, QRadioButton::indicator:checked {
                background-color: """ + COLOR_CYBER_PINK + """;
                border-color: """ + COLOR_CYBER_PINK + """;
            }

            QTabBar::pane {
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                background-color: """ + COLOR_CYBER_BG + """;
            }

            QTabBar::tab {
                background-color: """ + COLOR_CYBER_CARD + """;
                color: """ + COLOR_CYBER_MUTED + """;
                border: 1px solid """ + COLOR_CYBER_BORDER + """;
                padding: 6px 16px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
                font-weight: bold;
            }

            QTabBar::tab:selected {
                background-color: """ + COLOR_CYBER_BG + """;
                color: """ + COLOR_CYBER_CYAN + """;
                border: 1px solid """ + COLOR_CYBER_CYAN + """;
                border-bottom-color: """ + COLOR_CYBER_BG + """;
            }

            QTabBar::tab:hover {
                background-color: """ + COLOR_CYBER_BUTTON_HOVER + """;
                color: """ + COLOR_CYBER_PINK + """;
            }
        """

    _THEMES = {
        'Default': _THEME_DEFAULT,
        'Navy blue': _THEME_NAVY,
        'Hacker': _THEME_HACKER,
        'Sleek Dark': _THEME_SLEEK_DARK,
        'Cyberpunk': _THEME_CYBERPUNK,
        }

    @staticmethod
    def set_background_color(obj, red, green, blue):
        obj.setStyleSheet('background-color: rgb(%s, %s, %s)' %
                          (red, green, blue))

    @staticmethod
    def select_theme(theme):
        return UiUtils._THEMES[theme]

    @staticmethod
    def progressbar_stylesheet(color):

        return """
            QProgressBar {
                border: 1px solid gray;
                border-radius: 2px;
                text-align: center;
            }

            QProgressBar::chunk {
                border-radius: 2px;
                background-color: """ + color + """;
            }
            """
