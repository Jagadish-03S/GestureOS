"""Futuristic Cyber-Dark Glassmorphism QSS theme for GestureOS."""

DARK_THEME_QSS = """
QMainWindow, QWidget {
    background-color: #0D1017;
    color: #E6EDF3;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}

#Sidebar {
    background-color: #111622;
    border-right: 1px solid rgba(0, 212, 255, 0.16);
}

#SidebarTitle {
    color: #00D4FF;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1px;
}

#SidebarTagline {
    color: #8B949E;
    font-size: 11px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #9BA3B4;
    border: none;
    border-radius: 10px;
    padding: 11px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}

QPushButton#NavButton:hover {
    background-color: rgba(0, 212, 255, 0.08);
    color: #FFFFFF;
}

QPushButton#NavButton[active="true"] {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(0, 212, 255, 0.22), stop:1 rgba(139, 92, 246, 0.18));
    color: #00D4FF;
    border-left: 3px solid #00D4FF;
    font-weight: 600;
}

QFrame#GlassCard {
    background-color: rgba(22, 28, 42, 0.85);
    border: 1px solid rgba(0, 212, 255, 0.18);
    border-radius: 14px;
}

QFrame#GlassCard:hover {
    border: 1px solid rgba(0, 212, 255, 0.38);
}

QLabel#CardTitle {
    color: #8B949E;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

QLabel#CardValue {
    color: #F0F6FC;
    font-size: 20px;
    font-weight: 700;
}

QLabel#PageHeader {
    color: #F0F6FC;
    font-size: 22px;
    font-weight: 700;
}

QLabel#PageSubheader {
    color: #8B949E;
    font-size: 13px;
}

QPushButton#PrimaryButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00B4D8, stop:1 #7C3AED);
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
    font-size: 13px;
}

QPushButton#PrimaryButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00D4FF, stop:1 #8B5CF6);
}

QPushButton#DangerButton {
    background-color: rgba(239, 68, 68, 0.18);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.5);
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
}

QPushButton#DangerButton:hover {
    background-color: rgba(239, 68, 68, 0.32);
    color: #FFFFFF;
}

QPushButton#SecondaryButton {
    background-color: rgba(255, 255, 255, 0.06);
    color: #E6EDF3;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: 500;
}

QPushButton#SecondaryButton:hover {
    background-color: rgba(0, 212, 255, 0.14);
    border-color: rgba(0, 212, 255, 0.4);
}

QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {
    background-color: #161D2E;
    color: #E6EDF3;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 8px;
    padding: 6px 10px;
}

QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus {
    border: 1px solid #00D4FF;
}

QTableWidget {
    background-color: #131826;
    alternate-background-color: #171E30;
    color: #E6EDF3;
    border: 1px solid rgba(0, 212, 255, 0.15);
    border-radius: 10px;
    gridline-color: rgba(255, 255, 255, 0.06);
}

QHeaderView::section {
    background-color: #1A2236;
    color: #00D4FF;
    padding: 8px;
    border: none;
    font-weight: 600;
}

QScrollBar:vertical {
    background: #0D1017;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: rgba(0, 212, 255, 0.3);
    border-radius: 4px;
}
"""
