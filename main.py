import sys
from PySide6.QtWidgets import QApplication
from controller.register_controller import RegisterController

def main():
    app = QApplication(sys.argv)
    window = RegisterController()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
