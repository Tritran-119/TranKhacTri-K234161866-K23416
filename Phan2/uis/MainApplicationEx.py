from PyQt6.QtWidgets import QMainWindow, QMessageBox, QTableWidgetItem, QWidget, QVBoxLayout
from PyQt6.QtCore import Qt, QDate
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
import matplotlib.pyplot as plt
import pandas as pd

# Thay vì import LoginMainWindowEx ở đây, ta chỉ import các file cơ bản
from uis.MainApplication import Ui_MainWindow
# from uis.LoginMainWindowEx import LoginMainWindowEx # <--- DÒNG NÀY BỊ XÓA HOẶC BỊ COMMENT
from uis.EmployeeMainWindowEx import EmployeeMainWindowEx
from connectors.employee_connector import EmployeeConnector
from models.employee import Employee
from models.statistic import Statistic
from models.clustering import Clustering
from ui.ChartHandle import ChartHandle


class MainApplicationEx(Ui_MainWindow):
    def __init__(self, logged_in_employee: Employee):
        super().__init__()
        self.employee = logged_in_employee
        self.ec = EmployeeConnector()

        self.statistic_model = Statistic(connector=self.ec)
        self.clustering_model = Clustering(connector=self.ec)

        self.MainWindow = None
        self.chart_handle = ChartHandle()
        self.figure = plt.figure()
        self.crud_ui = None

    def setupUi(self, MainWindow):
        super().setupUi(MainWindow)
        self.MainWindow = MainWindow

        self.setupPlot()
        self.setupSignalAndSlot()
        self.setupRoleAccessControl()
        self.setupCrudTab()

        self.dateEditT1.setDate(QDate(2010, 12, 1))
        self.dateEditT2.setDate(QDate.currentDate())

        MainWindow.setWindowTitle(f"Ứng dụng Quản lý & Phân tích ({self.employee.Role}) - Trần Khắc Trí")

    def showWindow(self):
        self.MainWindow.showMaximized()

    def setupSignalAndSlot(self):
        self.actionLogout.triggered.connect(self.processLogout)
        self.tabWidget.currentChanged.connect(self.checkTabPermission)

        self.pushButtonMaxInvoice.clicked.connect(self.showMaxInvoice)
        self.pushButtonTopN.clicked.connect(self.showTopNCustomers)
        self.pushButtonCountryChart.clicked.connect(self.showCountryChart)

        self.pushButtonElbow.clicked.connect(self.showOptimalK)
        self.pushButtonRunKMeans.clicked.connect(self.runKMeansClustering)

    def setupRoleAccessControl(self):
        role = self.employee.Role.lower()
        can_crud = (role == 'admin')
        self.tabWidget.setTabEnabled(0, can_crud)
        can_stats = (role == 'admin' or role == 'reporter')
        self.tabWidget.setTabEnabled(1, can_stats)
        can_ml = (role == 'admin' or role == 'technical')
        self.tabWidget.setTabEnabled(2, can_ml)

        if not can_crud and can_stats:
            self.tabWidget.setCurrentIndex(1)
        elif not can_crud and not can_stats and can_ml:
            self.tabWidget.setCurrentIndex(2)

    def checkTabPermission(self, index):
        if not self.tabWidget.isTabEnabled(index):
            QMessageBox.critical(self.MainWindow,
                                 "Lỗi Truy Cập",
                                 "Bạn không có quyền truy cập vào chức năng này.")
            self.setupRoleAccessControl()

    def processLogout(self):
        """
        Thực hiện Logout: Import LoginMainWindowEx ngay trước khi sử dụng.
        """
        # --- ĐÂY LÀ PHẦN SỬA LỖI CIRCULAR IMPORT ---
        from uis.LoginMainWindowEx import LoginMainWindowEx
        # ---------------------------------------------

        self.MainWindow.close()
        login_window = QMainWindow()
        gui_login = LoginMainWindowEx()
        gui_login.setupUi(login_window)
        gui_login.showWindow()

    # --- LOGIC CHO TAB 1: CRUD EMPLOYEE (Nhúng) ---
    def setupCrudTab(self):
        self.crud_container = QWidget()
        self.crud_ui = EmployeeMainWindowEx(parent_widget=self.crud_container)
        dummy_window = QMainWindow()
        self.crud_ui.setupUi(dummy_window)
        self.tab_crud.setLayout(self.crud_ui.centralwidget.layout())

    # --- LOGIC CHO MATPLOTLIB VÀ BIỂU ĐỒ ---
    def setupPlot(self):
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self.MainWindow)
        self.verticalLayoutPlot.addWidget(self.toolbar)
        self.verticalLayoutPlot.addWidget(self.canvas)

    def showDataIntoTableWidget(self, df: pd.DataFrame, headers=None, reset_header=True):
        self.tableWidgetStatistic.setRowCount(0)

        if df is None or df.empty:
            self.tableWidgetStatistic.setColumnCount(1)
            if reset_header:
                self.tableWidgetStatistic.setHorizontalHeaderLabels(['Thông báo'])
            self.tableWidgetStatistic.insertRow(0)
            self.tableWidgetStatistic.setItem(0, 0, QTableWidgetItem("Không tìm thấy dữ liệu hoặc lỗi truy vấn."))
            return

        self.tableWidgetStatistic.setColumnCount(len(df.columns))
        self.tableWidgetStatistic.setHorizontalHeaderLabels(df.columns.tolist())

        for row_index, row_data in df.iterrows():
            self.tableWidgetStatistic.insertRow(row_index)
            for col_index, value in enumerate(row_data):
                try:
                    if isinstance(value, (int, float)):
                        display_value = f"{value:,.2f}"
                    else:
                        display_value = str(value)
                except:
                    display_value = str(value)

                item = QTableWidgetItem(display_value)
                self.tableWidgetStatistic.setItem(row_index, col_index, item)
        self.tableWidgetStatistic.resizeColumnsToContents()

    # --- LOGIC CHO TAB 2: THỐNG KÊ ---
    def setupStatsTab(self):
        pass

    def showMaxInvoice(self):
        df = self.statistic_model.getMaxInvoiceNo()
        self.showDataIntoTableWidget(df)

    def showTopNCustomers(self):
        try:
            N = int(self.lineEditN.text())
            T1 = self.dateEditT1.date().toString(Qt.DateFormat.ISODate)
            T2 = self.dateEditT2.date().toString(Qt.DateFormat.ISODate)

            df = self.statistic_model.getTopNCustomersBySale(N, T1, T2)
            self.showDataIntoTableWidget(df)

        except ValueError:
            QMessageBox.warning(self.MainWindow, "Lỗi Input", "Vui lòng nhập N là một số nguyên hợp lệ.")

    def showCountryChart(self):
        df = self.statistic_model.getCountryYearDistribution()

        if df is not None and not df.empty:
            self.showDataIntoTableWidget(df, reset_header=False)
            self.chart_handle.visualizeMultiBarChart(
                self.figure, self.canvas,
                df,
                columnX='Year', columnY='NumOrders', hueColumn='Country',
                title='Phân bố Đơn hàng theo Năm và Quốc gia'
            )
        else:
            self.showDataIntoTableWidget(None)

    # --- LOGIC CHO TAB 3: MACHINE LEARNING ---
    def setupMLTab(self):
        pass

    def showOptimalK(self):
        fig, message = self.clustering_model.find_optimal_k()

        if fig is not None:
            self.chart_handle.visualizeMatplotlibFigure(self.figure, self.canvas, fig, "Biểu đồ Elbow Method")
            QMessageBox.information(self.MainWindow, "Elbow Method", message)
        else:
            QMessageBox.critical(self.MainWindow, "Lỗi K-Means", message)

    def runKMeansClustering(self):
        try:
            K = int(self.lineEditK.text())
            df_clustered, summary = self.clustering_model.runKMeans(K)

            if df_clustered is not None:
                QMessageBox.information(self.MainWindow, "K-Means",
                                        f"Phân cụm thành công với K={K}. Đang hiển thị kết quả khách hàng theo cụm.")
                self.showClusterResults(df_clustered)
                self.chart_handle.visualizeScatterPlotKMeans(
                    self.figure, self.canvas,
                    df_clustered,
                    columnX='Frequency_log', columnY='Monetary_log', hueColumn='Cluster',
                    title=f'Phân cụm Khách hàng (K={K})'
                )
            else:
                QMessageBox.critical(self.MainWindow, "Lỗi K-Means", summary)

        except ValueError:
            QMessageBox.warning(self.MainWindow, "Lỗi Input", "Vui lòng nhập K là một số nguyên hợp lệ.")

    def showClusterResults(self, df_clustered):
        df = df_clustered[['CustomerID', 'Frequency', 'Monetary', 'Cluster']].sort_values(by='Cluster')
        self.tableWidgetClusters.setRowCount(0)
        self.tableWidgetClusters.setColumnCount(len(df.columns))
        self.tableWidgetClusters.setHorizontalHeaderLabels(['CustomerID', 'Frequency', 'Monetary', 'Cluster'])

        for row_index, row_data in df.iterrows():
            self.tableWidgetClusters.insertRow(row_index)
            for col_index, value in enumerate(row_data):
                self.tableWidgetClusters.setItem(row_index, col_index, QTableWidgetItem(str(value)))
        self.tableWidgetClusters.resizeColumnsToContents()

