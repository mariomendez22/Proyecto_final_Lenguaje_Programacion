STYLE = """
QWidget {
    font-family: "Segoe UI";
    font-size: 10pt;
    background: #f3f6fa;
    color: #203447;
}
QMainWindow, QDialog, QStackedWidget { background: #f3f6fa; }
QFrame#loginBrandPanel { background: #12364f; }
QFrame#loginFormPanel { background: #ffffff; }
QLabel#loginBrand { color: #ffffff; font-size: 17pt; font-weight: 800; letter-spacing: 2px; }
QLabel#loginIcon { color: #9bc3d5; font-size: 64pt; font-weight: 300; }
QLabel#loginWelcome { color: #ffffff; font-size: 19pt; font-weight: 750; }
QLabel#loginDescription { color: #c4d6e1; font-size: 9pt; }
QLabel#loginPanelFooter { color: #8fb0c3; font-size: 8pt; font-weight: 700; letter-spacing: 1px; }
QLabel#loginTitle { color: #173b56; font-size: 23pt; font-weight: 750; }
QLabel#loginSubtitle { color: #718096; font-size: 10pt; }
QLabel#loginFieldLabel { color: #40566b; font-weight: 700; background: transparent; }
QLineEdit#loginInput { background: #ffffff; border: 1px solid #cbd6e0; border-radius: 7px; padding: 10px 12px; color: #203447; }
QLineEdit#loginInput:focus { border: 1px solid #087894; }
QPushButton#loginButton { background: #087894; color: white; border: 0; border-radius: 7px; padding: 10px 15px; font-weight: 700; }
QPushButton#loginButton:hover { background: #06647d; }
QPushButton#loginShowPassword { background: #e4eaf0; color: #334e62; border: 1px solid #d2dce5; border-radius: 7px; padding: 7px 10px; }
QPushButton#loginShowPassword:hover { background: #d6e0e9; }
QLabel#loginHint { color: #b23b3b; font-size: 9pt; }
QLabel#loginLoading { color: #087894; font-size: 9pt; font-weight: 700; }
QLabel#loginFooter { color: #8a9aaa; font-size: 8pt; }
QLabel { background: transparent; }
QLabel#pageTitle, QLabel#title {
    font-size: 22pt; font-weight: 750; color: #173b56;
}
QLabel#muted { color: #718096; }
QLabel#fieldLabel { color: #40566b; font-weight: 650; }
QLabel#sectionTitle { font-size: 13pt; font-weight: 700; color: #1d4058; }
QLabel#cardTitle { color: #29485d; font-weight: 700; }
QLabel#sideCaption { color: #8fb0c3; font-size: 8pt; font-weight: 700; }
QLabel#infoNote {
    color: #23627a; background: #e7f3f7;
    border: 1px solid #c9e3eb; border-radius: 8px; padding: 10px;
}
QFrame#sidebar { background: #12364f; }
QLabel#brand { color: white; font-size: 17pt; font-weight: 800; letter-spacing: 1px; }
QLabel#sidebar QLabel { color: #d7e5ee; }
QLabel#sessionLabel {
    color: #b9d2df; background: transparent; border: 0; padding: 8px 2px;
    font-size: 9pt; font-weight: 600;
}
QPushButton {
    background: #087894; color: white; border: 0; border-radius: 7px;
    padding: 10px 15px; font-weight: 650;
}
QPushButton:hover { background: #06647d; }
QPushButton#navButton {
    text-align: left;
    background-color: transparent;
    color: #FFFFFF;
    border: 0;
    border-left: 4px solid transparent;
    border-radius: 0;
    padding: 12px 12px;
    font-weight: 650;
}
QPushButton#navButton:hover {
    background-color: rgba(255, 255, 255, 10);
    color: #FFFFFF;
}
QPushButton#navButton:checked {
    text-align: left;
    background-color: #1B4056;
    color: #FFFFFF;
    border: 0;
    border-left: 4px solid #9AB4C4;
    border-radius: 0;
    padding: 12px 12px;
    font-weight: 800;
}
QPushButton#navButton:checked:hover { background-color: #214A62; color: #FFFFFF; }
QPushButton#primaryButton { background: #087894; }
QPushButton#primaryButton:hover { background: #06647d; }
QPushButton#successButton { background: #16845b; }
QPushButton#successButton:hover { background: #116d4b; }
QPushButton#dangerButton { background: #c94b4b; }
QPushButton#dangerButton:hover { background: #ad3838; }
QPushButton#secondaryButton {
    background: #e4eaf0; color: #334e62; border: 1px solid #d2dce5;
}
QPushButton#secondaryButton:hover { background: #d6e0e9; }
QPushButton#logoutButton { background: #284f68; }
QFrame#dashboardCard, QFrame#formCard {
    background: white; border: 1px solid #e1e8ef; border-radius: 12px;
}
QFrame#movementHero {
    background: #eaf5f8; border: 1px solid #c9e2e9; border-radius: 13px;
}
QLabel#movementHeroTitle { color: #123f57; font-size: 16pt; font-weight: 800; }
QLabel#movementHeroDescription { color: #4c6879; font-size: 10pt; }
QPushButton#movementHeroButton {
    background: #087894; color: white; border: 0; border-radius: 8px;
    padding: 11px 18px; font-weight: 800;
}
QPushButton#movementHeroButton:hover { background: #06647d; }
QLineEdit, QTextEdit, QComboBox, QSpinBox {
    background: white; border: 1px solid #cbd6e0; border-radius: 7px;
    padding: 8px; min-height: 20px; selection-background-color: #087894;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #087894;
}
QTableWidget#dataTable, QTableWidget {
    background: white; alternate-background-color: #f6f9fb;
    gridline-color: #e7edf2; border: 1px solid #dfe7ee;
    border-radius: 8px; selection-background-color: #d9edf3;
    selection-color: #173b56;
}
QHeaderView::section {
    background: #eaf0f5; color: #304b60; padding: 10px;
    border: 0; border-bottom: 1px solid #dce5ec; font-weight: 700;
}
QLabel#connectionStatus {
    color: #16734f; background: #e4f5ec; border-radius: 12px;
    padding: 8px 12px; font-weight: 650;
}
QLabel#toast {
    background: #173b56; color: white; border-radius: 9px;
    padding: 14px; font-weight: 650;
}
QStatusBar { background: #eaf0f5; color: #40566b; }
QMessageBox { background: #f3f6fa; }
QMessageBox QLabel { color: #203447; background: transparent; padding: 4px; }
QMessageBox QPushButton {
    min-width: 88px; padding: 8px 16px; background: #087894;
    color: white; border-radius: 6px;
}
QMessageBox QPushButton:hover { background: #06647d; }

/* Acabado visual renovado para la interfaz Fluent */
QWidget#appCentral { background: #F4F6FA; }
QWidget#contentArea { background: transparent; }
QFrame#topHeader {
    background: #FFFFFF; border: 1px solid #E6EAF0; border-radius: 14px;
}
QLabel#headerTitle { color: #172B4D; font-size: 18pt; font-weight: 750; }
QLabel#userPill {
    color: #2454A6; background: #EAF1FF; border: 1px solid #D5E3FF;
    border-radius: 16px; padding: 8px 13px; font-weight: 650;
}
QFrame#formCard, CardWidget {
    background: #FFFFFF; border: 1px solid #E5EAF1; border-radius: 14px;
}
QLabel#pageTitle { color: #172B4D; font-size: 21pt; font-weight: 750; }
QLabel#sectionTitle { color: #243B5A; font-size: 13pt; font-weight: 700; }
QLineEdit, QTextEdit, QComboBox, QSpinBox {
    background: #FFFFFF; color: #26364B; border: 1px solid #D7DFEA;
    border-radius: 8px; padding: 9px 11px; min-height: 22px;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #4B83E6; background: #FFFFFF;
}
QTableWidget#dataTable, QTableWidget {
    background: #FFFFFF; alternate-background-color: #F7F9FC;
    gridline-color: #EDF0F5; border: 1px solid #E4E9F0; border-radius: 12px;
    selection-background-color: #E6EEFF; selection-color: #193B78;
}
QHeaderView::section {
    background: #F1F4F9; color: #42536B; padding: 13px 10px;
    border: 0; border-bottom: 1px solid #E2E8F0; font-weight: 750;
}
QTableWidget::item { padding: 7px 8px; }
QTableWidget { font-size: 10.5pt; }
QPushButton#successButton { background: #16845B; }
QPushButton#dangerButton { background: #D64545; }
QPushButton#secondaryButton { background: #EEF2F7; color: #334155; border: 1px solid #DCE3EC; }
QStatusBar { background: #F4F6FA; color: #66758A; border-top: 1px solid #E6EAF0; }
QFrame#metricCard {
    background: #FFFFFF; border: 1px solid #E5EAF1; border-radius: 13px;
}
QLabel#metricCaption { color: #66758A; font-size: 9pt; font-weight: 650; }
QLabel#metricValue { color: #172B4D; font-size: 23pt; font-weight: 800; }
"""


