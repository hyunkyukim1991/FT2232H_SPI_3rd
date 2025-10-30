
from PySide6.QtWidgets import QMainWindow
from ui.register_controller_ui import Ui_RegisterTreeViewer
from comm.ft2232h_comm import FT2232HComm

import sys
import json
import pandas as pd
from openpyxl import load_workbook
from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox
from PySide6.QtCore import Qt
from ui.register_controller_ui import Ui_RegisterTreeViewer
from ui.uint32_spinbox import UInt32SpinBox

# FT2232H 통신 모듈(예시)
# from comm.ft2232h_comm import FT2232HComm

class RegisterController(QMainWindow):
    def log_message(self, message):
        """로그 메시지 출력 및 UI 로그 위젯에 추가 (2nd 버전 참고)"""
        print(message)
        if hasattr(self.ui, 'log_browser'):
            try:
                self.ui.log_browser.append(message)
            except Exception:
                pass
    # --- UI slot 메서드 기본 구현 ---
    def on_tree_item_clicked(self, item, column):
        pass

    def on_tree_selection_changed(self):
        pass

    def on_connect_clicked(self):
        # 이미 연결되어 있으면 중복 연결 방지
        if hasattr(self, 'ftdi_comm') and self.ftdi_comm and self.ftdi_comm.connected:
            QMessageBox.information(self, "연결", "이미 FT2232H에 연결되어 있습니다.")
            return
        try:
            protocol = self.ui.protocol_combo.currentText() if hasattr(self.ui, 'protocol_combo') else "SPI"
            url = self.ui.url_edit.text() if hasattr(self.ui, 'url_edit') else "ftdi://ftdi:232h/1"
            frequency = int(self.ui.freq_edit.text()) if hasattr(self.ui, 'freq_edit') else 1000000
            self.ftdi_comm = FT2232HComm(protocol=protocol, url=url, freq=frequency, mode=getattr(self, 'spi_mode', 0))
            self.ftdi_comm.connect()
            # UI 상태 변경 (2nd 버전 참고)
            if hasattr(self.ui, 'connect_btn'):
                self.ui.connect_btn.setEnabled(False)
            if hasattr(self.ui, 'disconnect_btn'):
                self.ui.disconnect_btn.setEnabled(True)
            if hasattr(self.ui, 'write_btn'):
                self.ui.write_btn.setEnabled(True)
            if hasattr(self.ui, 'write_all_btn'):
                self.ui.write_all_btn.setEnabled(True)
            if hasattr(self.ui, 'read_btn'):
                self.ui.read_btn.setEnabled(True)
            if hasattr(self.ui, 'read_all_btn'):
                self.ui.read_all_btn.setEnabled(True)
            if hasattr(self.ui, 'single_write_btn'):
                self.ui.single_write_btn.setEnabled(True)
            if hasattr(self.ui, 'single_read_btn'):
                self.ui.single_read_btn.setEnabled(True)
            QMessageBox.information(self, "연결 성공", f"FT2232H({protocol}) 연결에 성공했습니다.")
            self.log_message(f"✅ FT2232H {protocol} 연결 성공: {url} @ {frequency}")
        except Exception as e:
            QMessageBox.critical(self, "연결 실패", f"FT2232H 연결 실패: {e}")
            self.log_message(f"❌ FT2232H {protocol} 연결 실패: {e}")

    def on_disconnect_clicked(self):
        if self.ftdi_comm and self.ftdi_comm.connected:
            try:
                self.ftdi_comm.disconnect()
                self.ftdi_comm = None
                # UI 상태 변경 (2nd 버전 참고)
                if hasattr(self.ui, 'connect_btn'):
                    self.ui.connect_btn.setEnabled(True)
                if hasattr(self.ui, 'disconnect_btn'):
                    self.ui.disconnect_btn.setEnabled(False)
                if hasattr(self.ui, 'write_btn'):
                    self.ui.write_btn.setEnabled(False)
                if hasattr(self.ui, 'write_all_btn'):
                    self.ui.write_all_btn.setEnabled(False)
                if hasattr(self.ui, 'read_btn'):
                    self.ui.read_btn.setEnabled(False)
                if hasattr(self.ui, 'read_all_btn'):
                    self.ui.read_all_btn.setEnabled(False)
                if hasattr(self.ui, 'single_write_btn'):
                    self.ui.single_write_btn.setEnabled(False)
                if hasattr(self.ui, 'single_read_btn'):
                    self.ui.single_read_btn.setEnabled(False)
                QMessageBox.information(self, "연결 해제", "FT2232H 연결이 해제되었습니다.")
                self.log_message(f"🔌 FT2232H {self.current_protocol} 연결 해제")
            except Exception as e:
                QMessageBox.critical(self, "연결 해제 실패", f"연결 해제 중 오류: {e}")
                self.log_message(f"❌ 연결 해제 오류: {e}")
        else:
            QMessageBox.information(self, "연결 해제", "이미 연결이 해제되어 있습니다.")

    def on_simulate_clicked(self):
        print(f"🎭 FT2232H {self.current_protocol} 시뮬레이션 연결 버튼 클릭됨")
        try:
            self.simulation_mode = True
            self.simulation_registers.clear()
            if hasattr(self.ui, 'connect_btn'):
                self.ui.connect_btn.setEnabled(False)
            if hasattr(self.ui, 'disconnect_btn'):
                self.ui.disconnect_btn.setEnabled(True)
            if hasattr(self.ui, 'simulate_btn'):
                self.ui.simulate_btn.setEnabled(False)
            if hasattr(self.ui, 'write_btn'):
                self.ui.write_btn.setEnabled(True)
            if hasattr(self.ui, 'write_all_btn'):
                self.ui.write_all_btn.setEnabled(True)
            if hasattr(self.ui, 'read_btn'):
                self.ui.read_btn.setEnabled(True)
            if hasattr(self.ui, 'read_all_btn'):
                self.ui.read_all_btn.setEnabled(True)
            if hasattr(self.ui, 'single_write_btn'):
                self.ui.single_write_btn.setEnabled(True)
            if hasattr(self.ui, 'single_read_btn'):
                self.ui.single_read_btn.setEnabled(True)
            self.log_message(f"🎭 FT2232H {self.current_protocol} 시뮬레이션 연결 성공 (하드웨어 없이 테스트 모드)")
        except Exception as e:
            QMessageBox.critical(self, "시뮬레이션 오류", f"시뮬레이션 연결 실패:\n{str(e)}")
            self.log_message(f"❌ 시뮬레이션 연결 실패: {str(e)}")

    def on_single_write_clicked(self):
        pass

    def on_single_read_clicked(self):
        pass

    def on_addr_changed(self, text):
        pass

    def on_data_changed(self, text):
        pass

    def on_hex_value_changed(self, value):
        pass

    def on_clear_log_clicked(self):
        pass

    def on_write_clicked(self):
        if not self.ftdi_comm or not self.ftdi_comm.connected:
            QMessageBox.warning(self, "경고", "FT2232H에 연결되어 있지 않습니다.")
            return
        try:
            addr = int(self.ui.addr_edit.text(), 16)
            value = int(self.ui.data_edit.text(), 16)
            self.ftdi_comm.write_register(addr, value)
            QMessageBox.information(self, "쓰기 성공", f"0x{addr:02X} <= 0x{value:08X} 쓰기 완료")
        except Exception as e:
            QMessageBox.critical(self, "쓰기 실패", f"레지스터 쓰기 실패: {e}")

    def on_write_all_clicked(self):
        if not self.ftdi_comm or not self.ftdi_comm.connected:
            QMessageBox.warning(self, "경고", "FT2232H에 연결되어 있지 않습니다.")
            return
        tree = self.ui.tree_widget
        count = 0
        failed = 0
        def write_item(item):
            nonlocal count, failed
            # 주소/값은 트리 아이템의 데이터(예: column 0: addr, column 1: value)로 가정
            try:
                addr = int(item.text(0), 16)
                value = int(item.text(1), 16)
                self.ftdi_comm.write_register(addr, value)
                count += 1
            except Exception as e:
                failed += 1
        def recurse(item):
            for i in range(item.childCount()):
                child = item.child(i)
                write_item(child)
                recurse(child)
        for i in range(tree.topLevelItemCount()):
            item = tree.topLevelItem(i)
            write_item(item)
            recurse(item)
        QMessageBox.information(self, "일괄 쓰기", f"{count}개 쓰기 성공, {failed}개 실패")

    def on_read_clicked(self):
        if not self.ftdi_comm or not self.ftdi_comm.connected:
            QMessageBox.warning(self, "경고", "FT2232H에 연결되어 있지 않습니다.")
            return
        try:
            addr = int(self.ui.addr_edit.text(), 16)
            value = self.ftdi_comm.read_register(addr)
            self.ui.data_edit.setText(f"{value:08X}")
            QMessageBox.information(self, "읽기 성공", f"0x{addr:02X} => 0x{value:08X} 읽기 완료")
        except Exception as e:
            QMessageBox.critical(self, "읽기 실패", f"레지스터 읽기 실패: {e}")

    def on_read_all_clicked(self):
        if not self.ftdi_comm or not self.ftdi_comm.connected:
            QMessageBox.warning(self, "경고", "FT2232H에 연결되어 있지 않습니다.")
            return
        tree = self.ui.tree_widget
        count = 0
        failed = 0
        def read_item(item):
            nonlocal count, failed
            try:
                addr = int(item.text(0), 16)
                value = self.ftdi_comm.read_register(addr)
                item.setText(1, f"{value:08X}")
                count += 1
            except Exception as e:
                failed += 1
        def recurse(item):
            for i in range(item.childCount()):
                child = item.child(i)
                read_item(child)
                recurse(child)
        for i in range(tree.topLevelItemCount()):
            item = tree.topLevelItem(i)
            read_item(item)
            recurse(item)
        QMessageBox.information(self, "일괄 읽기", f"{count}개 읽기 성공, {failed}개 실패")

    def on_protocol_changed(self, protocol):
        """프로토콜 변경 이벤트 처리 (2nd 버전 로직 반영)"""
        print(f"📡 프로토콜 변경: {protocol}")
        self.current_protocol = protocol
        # 현재 연결이 있으면 해제
        if getattr(self, 'ftdi_comm', None) and self.ftdi_comm.connected:
            self.on_disconnect_clicked()
        # Setup ComboBox 옵션 업데이트
        if hasattr(self.ui, 'setup_combo'):
            self.ui.setup_combo.clear()
        # 프로토콜에 따라 UI 업데이트
        if protocol == "SPI":
            if hasattr(self.ui, 'freq_label'):
                self.ui.freq_label.setText("SPI Frequency:")
            if hasattr(self.ui, 'freq_edit'):
                self.ui.freq_edit.setText("1000000")
            if hasattr(self.ui, 'setup_combo'):
                self.ui.setup_combo.addItem("Mode 0 (CPOL=0, CPHA=0)")
                self.ui.setup_combo.addItem("Mode 1 (CPOL=0, CPHA=1)")
                self.ui.setup_combo.addItem("Mode 2 (CPOL=1, CPHA=0)")
                self.ui.setup_combo.addItem("Mode 3 (CPOL=1, CPHA=1)")
                self.ui.setup_combo.setCurrentIndex(0)
        elif protocol == "I2C":
            if hasattr(self.ui, 'freq_label'):
                self.ui.freq_label.setText("I2C Frequency:")
            if hasattr(self.ui, 'freq_edit'):
                self.ui.freq_edit.setText("100000")
            if hasattr(self.ui, 'setup_combo'):
                self.ui.setup_combo.addItem("Standard Mode (100kHz)")
                self.ui.setup_combo.addItem("Fast Mode (400kHz)")
                self.ui.setup_combo.addItem("Fast Mode Plus (1MHz)")
                self.ui.setup_combo.addItem("High Speed Mode (3.4MHz)")
                self.ui.setup_combo.setCurrentIndex(0)
        elif protocol == "UART":
            if hasattr(self.ui, 'freq_label'):
                self.ui.freq_label.setText("Baud Rate:")
            if hasattr(self.ui, 'freq_edit'):
                self.ui.freq_edit.setText("115200")
            if hasattr(self.ui, 'setup_combo'):
                self.ui.setup_combo.addItem("8N1 (8 data, No parity, 1 stop)")
                self.ui.setup_combo.addItem("8E1 (8 data, Even parity, 1 stop)")
                self.ui.setup_combo.addItem("8O1 (8 data, Odd parity, 1 stop)")
                self.ui.setup_combo.addItem("7E1 (7 data, Even parity, 1 stop)")
                self.ui.setup_combo.addItem("7O1 (7 data, Odd parity, 1 stop)")
                self.ui.setup_combo.setCurrentIndex(0)
        self.log_message(f"📡 프로토콜 변경: {protocol}")

    def on_setup_changed(self, setup_text):
        print(f"⚙️ Setup 변경: {setup_text}")
        if self.current_protocol == "SPI":
            if "Mode 0" in setup_text:
                self.spi_mode = 0
            elif "Mode 1" in setup_text:
                self.spi_mode = 1
            elif "Mode 2" in setup_text:
                self.spi_mode = 2
            elif "Mode 3" in setup_text:
                self.spi_mode = 3
            else:
                self.spi_mode = 0
            print(f"🔧 SPI 모드 설정: {self.spi_mode}")
            self.log_message(f"⚙️ SPI 모드 설정: {setup_text}")
        elif self.current_protocol == "I2C":
            if hasattr(self.ui, 'freq_edit'):
                if "Standard Mode" in setup_text:
                    self.ui.freq_edit.setText("100000")
                elif "Fast Mode (400kHz)" in setup_text:
                    self.ui.freq_edit.setText("400000")
                elif "Fast Mode Plus" in setup_text:
                    self.ui.freq_edit.setText("1000000")
                elif "High Speed Mode" in setup_text:
                    self.ui.freq_edit.setText("3400000")
            print(f"🔧 I2C 설정: {setup_text}")
            self.log_message(f"⚙️ I2C 설정: {setup_text}")
        elif self.current_protocol == "UART":
            self.uart_config = setup_text
            print(f"🔧 UART 설정: {setup_text}")
            self.log_message(f"⚙️ UART 설정: {setup_text}")
    def show_about(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "About", "FT2232H SPI Tool\n버전: 3rd\n제작자: Your Name")
    def show_protocol_guide(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "프로토콜 가이드", "FT2232H SPI/I2C/UART 프로토콜 가이드입니다.\n(여기에 실제 가이드 내용을 추가하세요)")

    def __init__(self):
        super().__init__()
        self.ui = Ui_RegisterTreeViewer()
        self.ui.setupUi(self)
        self.setWindowTitle("FT2232H Register Controller")

        # 주요 상태 변수 (간략화)
        self.current_protocol = "SPI"
        self.spi = None
        self.simulation_mode = False
        self.simulation_registers = {}
        self.current_register = None
        self.current_field = None
        self.register_data_store = {}
        self.data = None
        self.ftdi_comm = None  # FT2232HComm 인스턴스

        # UI 연결
        self.connect_signals()


    def connect_signals(self):
        # 파일/메뉴
        self.ui.action_open_excel.triggered.connect(self.open_excel_file)
        self.ui.action_save_json.triggered.connect(self.save_json_file)
        self.ui.action_exit.triggered.connect(self.close)
        self.ui.action_expand_all.triggered.connect(self.ui.tree_widget.expandAll)
        self.ui.action_collapse_all.triggered.connect(self.ui.tree_widget.collapseAll)
        self.ui.action_protocol_guide.triggered.connect(self.show_protocol_guide)
        self.ui.action_about.triggered.connect(self.show_about)

        # 트리 위젯
        self.ui.tree_widget.itemClicked.connect(self.on_tree_item_clicked)
        self.ui.tree_widget.itemSelectionChanged.connect(self.on_tree_selection_changed)

        # 연결/해제/시뮬레이션 버튼
        self.ui.connect_btn.clicked.connect(self.on_connect_clicked)
        self.ui.disconnect_btn.clicked.connect(self.on_disconnect_clicked)
        self.ui.simulate_btn.clicked.connect(self.on_simulate_clicked)

        # 단일 레지스터 읽기/쓰기
        self.ui.single_write_btn.clicked.connect(self.on_single_write_clicked)
        self.ui.single_read_btn.clicked.connect(self.on_single_read_clicked)
        self.ui.addr_edit.textChanged.connect(self.on_addr_changed)
        self.ui.data_edit.textChanged.connect(self.on_data_changed)

        # 32비트 SpinBox 및 비트버튼
        self.ui.hex_value_spinbox.valueChanged.connect(self.on_hex_value_changed)
        self.ui.clear_log_btn.clicked.connect(self.on_clear_log_clicked)

        # SPI/I2C/UART 레지스터 제어 버튼
        self.ui.write_btn.clicked.connect(self.on_write_clicked)
        self.ui.write_all_btn.clicked.connect(self.on_write_all_clicked)
        self.ui.read_btn.clicked.connect(self.on_read_clicked)
        self.ui.read_all_btn.clicked.connect(self.on_read_all_clicked)

        # 프로토콜/설정 콤보박스
        self.ui.protocol_combo.currentTextChanged.connect(self.on_protocol_changed)
        self.ui.setup_combo.currentTextChanged.connect(self.on_setup_changed)

    def open_excel_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "엑셀 파일 열기", "", "Excel Files (*.xlsx *.xls)")
        if file_path:
            self.load_excel_file(file_path)

    def load_excel_file(self, file_path):
        try:
            import pandas as pd
            from PySide6.QtWidgets import QTreeWidgetItem
            df = pd.read_excel(file_path, header=None)
            self.data = df.to_dict()
            tree = self.ui.tree_widget
            tree.clear()
            tree.setColumnCount(2)
            tree.setHeaderLabels(["주소", "값"])
            for idx, row in df.iterrows():
                # 엑셀의 첫 번째 열: 주소, 두 번째 열: 값으로 가정
                try:
                    addr = str(row[0]).strip()
                    value = str(row[1]).strip() if len(row) > 1 else ""
                    item = QTreeWidgetItem([addr, value])
                    tree.addTopLevelItem(item)
                except Exception:
                    continue
            QMessageBox.information(self, "성공", f"엑셀 파일 로드 및 트리 업데이트 완료: {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "오류", f"엑셀 파일 로드 실패: {e}")

    def save_json_file(self):
        if not self.data:
            QMessageBox.warning(self, "경고", "저장할 데이터가 없습니다.")
            return
        file_path, _ = QFileDialog.getSaveFileName(self, "JSON 파일로 저장", "", "JSON Files (*.json)")
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.data, f, ensure_ascii=False, indent=2)
                QMessageBox.information(self, "성공", f"JSON 저장 완료: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "오류", f"JSON 저장 실패: {e}")
