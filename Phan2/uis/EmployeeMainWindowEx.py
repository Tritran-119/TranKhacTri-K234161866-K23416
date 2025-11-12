from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTableWidgetItem, QMessageBox, QWidget, QGridLayout, QVBoxLayout

# Import từ các thư mục con trong dự án (dùng đường dẫn tương đối)
from connectors.employee_connector import EmployeeConnector
from models.employee import Employee
from uis.EmployeeMainWindow import Ui_EmployeeCrud  # Kế thừa giao diện CRUD


class EmployeeMainWindowEx(Ui_EmployeeCrud):
    def __init__(self, parent_widget: QWidget):
        self.ec = EmployeeConnector()
        self.parent_widget = parent_widget  # Widget cha (Tab 1) để nhúng giao diện vào
        self.roles = ['admin', 'technical', 'reporter']  # Các Role cố định

    def setupUi(self, MainWindow):
        super().setupUi(MainWindow)
        self.MainWindow = MainWindow

        # Nhúng giao diện CRUD vào Tab 1 của MainApplicationEx
        self.parent_widget.setLayout(QGridLayout())
        self.parent_widget.layout().addWidget(self.centralwidget)

        self.comboBoxRole.addItems(self.roles)  # Thêm các Role vào ComboBox

        self.displayEmployeesIntoTable()
        self.setupSignalAndSlot()

    def showWindow(self):
        # Không dùng hàm này vì nó là widget con
        pass

    def displayEmployeesIntoTable(self):
        """
        Lấy tất cả nhân viên từ DB và hiển thị lên bảng.
        """
        self.employees = self.ec.get_all_employee()
        self.tableWidgetEmployee.setRowCount(0)

        if not self.employees:
            return

        for emp in self.employees:
            row = self.tableWidgetEmployee.rowCount()
            self.tableWidgetEmployee.insertRow(row)

            # 5 Cột: ID, Name, Email, Password, Role
            data_list = [str(emp.EmployeeID), emp.Name, emp.Email, emp.Password, emp.Role]

            for col, data in enumerate(data_list):
                item = QTableWidgetItem(data)
                self.tableWidgetEmployee.setItem(row, col, item)

    def setupSignalAndSlot(self):
        self.pushButtonNew.clicked.connect(self.clear_all)
        self.pushButtonSave.clicked.connect(self.save_employee)
        self.pushButtonUpdate.clicked.connect(self.update_employee)
        self.pushButtonDelete.clicked.connect(self.delete_employee)
        self.tableWidgetEmployee.itemSelectionChanged.connect(self.show_detail)

    def clear_all(self):
        self.lineEditId.setText("")
        self.lineEditName.clear()
        self.lineEditEmail.setText("")
        self.lineEditPassword.setText("")
        self.comboBoxRole.setCurrentIndex(0)
        self.lineEditName.setFocus()

    def get_employee_from_ui(self):
        """ Lấy dữ liệu từ các trường nhập liệu trên UI """
        emp = Employee()
        if self.lineEditId.text():
            emp.EmployeeID = int(self.lineEditId.text())
        emp.Name = self.lineEditName.text()
        emp.Email = self.lineEditEmail.text()
        emp.Password = self.lineEditPassword.text()
        emp.Role = self.comboBoxRole.currentText()
        return emp

    def show_detail(self):
        """ Hiển thị thông tin chi tiết khi click vào một dòng """
        try:
            row_index = self.tableWidgetEmployee.currentRow()
            if row_index < 0: return

            id_text = self.tableWidgetEmployee.item(row_index, 0).text()
            emp = self.ec.get_detail_infor(id_text)

            if emp is not None:
                self.lineEditId.setText(str(emp.EmployeeID))
                self.lineEditName.setText(emp.Name)
                self.lineEditEmail.setText(emp.Email)
                self.lineEditPassword.setText(emp.Password)
                self.comboBoxRole.setCurrentText(emp.Role)
        except Exception as e:
            print("Lỗi hiển thị chi tiết:", e)

    def save_employee(self):
        """ Lưu (Thêm mới) nhân viên """
        emp = self.get_employee_from_ui()
        if emp.EmployeeID is not None:
            QMessageBox.warning(self.MainWindow, "Lỗi", "Không thể dùng Save cho bản ghi đã tồn tại. Dùng New trước!")
            return

        result = self.ec.insert_one_employee(emp)
        if result > 0:
            self.displayEmployeesIntoTable()
            self.clear_all()
            QMessageBox.information(self.MainWindow, "Thành công", "Thêm nhân viên thành công!")
        else:
            QMessageBox.critical(self.MainWindow, "Lỗi", "Lỗi lưu dữ liệu. Kiểm tra Email/DB.")

    def update_employee(self):
        """ Cập nhật thông tin nhân viên """
        emp = self.get_employee_from_ui()
        if emp.EmployeeID is None:
            QMessageBox.warning(self.MainWindow, "Lỗi", "Vui lòng chọn nhân viên cần cập nhật (click vào bảng).")
            return

        result = self.ec.update_one_employee(emp)
        if result > 0:
            self.displayEmployeesIntoTable()
            QMessageBox.information(self.MainWindow, "Thành công", "Cập nhật nhân viên thành công!")
        else:
            QMessageBox.critical(self.MainWindow, "Lỗi", "Lỗi cập nhật dữ liệu. Kiểm tra DB.")

    def delete_employee(self):
        """ Xóa nhân viên """
        try:
            emp_id = int(self.lineEditId.text())

            reply = QMessageBox.question(self.MainWindow, 'Xác nhận',
                                         f"Bạn có chắc muốn xóa nhân viên ID={emp_id}?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

            if reply == QMessageBox.StandardButton.Yes:
                result = self.ec.delete_one_employee(emp_id)
                if result > 0:
                    self.displayEmployeesIntoTable()
                    self.clear_all()
                    QMessageBox.information(self.MainWindow, "Thành công", "Xóa nhân viên thành công!")
                else:
                    QMessageBox.critical(self.MainWindow, "Lỗi", "Lỗi xóa dữ liệu.")
        except ValueError:
            QMessageBox.warning(self.MainWindow, "Lỗi", "Vui lòng chọn ID nhân viên cần xóa.")