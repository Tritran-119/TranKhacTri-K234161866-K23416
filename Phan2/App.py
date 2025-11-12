import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from uis.LoginMainWindowEx import LoginMainWindowEx

# App.py là file chạy chính của dự án
if __name__ == "__main__":
    try:
        qApp = QApplication(sys.argv)
        qmainWindow = QMainWindow()

        # Bắt đầu bằng cửa sổ Đăng nhập
        window = LoginMainWindowEx()
        window.setupUi(qmainWindow)
        window.showWindow()

        sys.exit(qApp.exec())

    except Exception as e:
        print("Lỗi khởi chạy ứng dụng:", e)