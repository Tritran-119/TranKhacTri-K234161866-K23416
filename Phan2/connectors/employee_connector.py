from connectors.connector import Connector
from models.employee import Employee
import traceback


class EmployeeConnector(Connector):

    def login(self, email, pwd):
        """
        Hàm kiểm tra đăng nhập cho database 'um3la'
        """
        try:
            sql = "SELECT * FROM employee WHERE Email=%s AND Password=%s"
            val = (email, pwd)
            dataset = self.fetchone(sql, val)

            if dataset is None:
                return None

            # Khớp 5 cột từ DB (um3la.employee)
            # dataset[0] = EmployeeID
            # dataset[1] = Name
            # dataset[2] = Email
            # dataset[3] = Password
            # dataset[4] = Role
            emp = Employee(EmployeeID=dataset[0],
                           Name=dataset[1],
                           Email=dataset[2],
                           Password=dataset[3],
                           Role=dataset[4])
            return emp
        except:
            traceback.print_exc()
            return None

    def get_all_employee(self):
        """
        Lấy tất cả nhân viên (dùng cho Tab CRUD của Admin)
        """
        try:
            sql = "SELECT * FROM employee"
            datasets = self.fetchall(sql, None)
            employees = []
            if datasets is None:
                return employees

            for dataset in datasets:
                emp = Employee(EmployeeID=dataset[0],
                               Name=dataset[1],
                               Email=dataset[2],
                               Password=dataset[3],
                               Role=dataset[4])
                employees.append(emp)
            return employees
        except:
            traceback.print_exc()
            return []

    def get_detail_infor(self, id):
        """
        Lấy chi tiết 1 nhân viên (dùng khi click vào bảng)
        """
        try:
            sql = "SELECT * FROM employee WHERE EmployeeID=%s"
            val = (id,)
            dataset = self.fetchone(sql, val)

            if dataset is None:
                return None

            emp = Employee(EmployeeID=dataset[0],
                           Name=dataset[1],
                           Email=dataset[2],
                           Password=dataset[3],
                           Role=dataset[4])
            return emp
        except:
            traceback.print_exc()
            return None

    def insert_one_employee(self, emp):
        """
        Thêm 1 nhân viên mới (CREATE)
        """
        try:
            sql = "INSERT INTO `employee` (`Name`, `Email`, `Password`, `Role`) VALUES (%s, %s, %s, %s)"
            val = (emp.Name, emp.Email, emp.Password, emp.Role)
            result = self.insert_one(sql, val)
            return result
        except:
            traceback.print_exc()
            return -1

    def update_one_employee(self, emp):
        """
        Cập nhật 1 nhân viên (UPDATE)
        """
        try:
            sql = "UPDATE `employee` SET `Name`=%s, `Email`=%s, `Password`=%s, `Role`=%s WHERE `EmployeeID`=%s"
            val = (emp.Name, emp.Email, emp.Password, emp.Role, emp.EmployeeID)
            result = self.update_or_delete_one(sql, val)
            return result
        except:
            traceback.print_exc()
            return -1

    def delete_one_employee(self, id):
        """
        Xóa 1 nhân viên (DELETE)
        """
        try:
            sql = "DELETE FROM `employee` WHERE `EmployeeID`=%s"
            val = (id,)
            result = self.update_or_delete_one(sql, val)
            return result
        except:
            traceback.print_exc()
            return -1