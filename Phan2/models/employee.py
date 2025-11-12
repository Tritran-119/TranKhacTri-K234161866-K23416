class Employee:
    def __init__(self, EmployeeID=None, Name=None, Email=None, Password=None, Role=None):
        """
        Khởi tạo Model Employee dựa trên 5 cột của database 'um3la'
        """
        self.EmployeeID = EmployeeID
        self.Name = Name
        self.Email = Email
        self.Password = Password
        self.Role = Role  # Cột quan trọng để phân quyền

    def __str__(self):
        info = "{}\t{}\t{}\t{}".format(self.EmployeeID, self.Name,
                                         self.Email, self.Role)
        return info