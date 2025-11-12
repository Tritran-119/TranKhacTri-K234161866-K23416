from PyQt6.QtWidgets import QMessageBox, QMainWindow

# Import từ các thư mục con trong dự án (dùng đường dẫn tương đối)
from connectors.employee_connector import EmployeeConnector
from uis.MainApplicationEx import MainApplicationEx  # Sẽ được code ở bước sau
from uis.LoginMainWindow import Ui_MainWindow


class LoginMainWindowEx(Ui_MainWindow):
    def __init__(self):
        # Khởi tạo EmployeeConnector và kết nối DB ngay
        self.ec = EmployeeConnector()
        self.db_conn = self.ec.connect()
        # Biến lưu trữ người dùng đã đăng nhập thành công
        self.logged_in_employee = None

    def setupUi(self, MainWindow):
        super().setupUi(MainWindow)
        self.MainWindow = MainWindow
        self.setupSignalAndSlot()

        # Kiểm tra kết nối DB
        if self.db_conn is None:
            self.pushButtonLogin.setEnabled(False)
            QMessageBox.critical(self.MainWindow,
                                 "Lỗi Kết Nối",
                                 "Không thể kết nối đến Database 'um3la'. Vui lòng kiểm tra lại cấu hình và MySQL Server.")

    def showWindow(self):
        self.MainWindow.show()

    def setupSignalAndSlot(self):
        self.pushButtonLogin.clicked.connect(self.process_login)

    def process_login(self):
        email = self.lineEditEmail.text()
        pwd = self.lineEditPassword.text()

        # 1. Thực hiện đăng nhập
        employee = self.ec.login(email, pwd)

        if employee is None:
            # Đăng nhập thất bại
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText("Đăng nhập thất bại. Vui lòng kiểm tra lại Email và Mật khẩu.")
            msg.setWindowTitle("Login Failed")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
        else:
            # Đăng nhập thành công
            self.logged_in_employee = employee
            QMessageBox.information(self.MainWindow,
                                    "Đăng nhập Thành công",
                                    f"Chào mừng {employee.Name} (Role: {employee.Role})")

            # 2. Chuyển sang Cửa sổ Chính (MainApplication)
            # Khởi tạo MainApplicationEx và truyền thông tin người dùng
            self.gui_main = MainApplicationEx(logged_in_employee=employee)
            self.main_window = QMainWindow()  # Tạo QMainWindow mới cho cửa sổ chính
            self.gui_main.setupUi(self.main_window)
            self.gui_main.showWindow()

            # 3. Đóng cửa sổ Login
            self.MainWindow.close()