from connectors.connector import Connector
import pandas as pd
import traceback


class Statistic:
    def __init__(self, connector: Connector):
        self.connector = connector
        self.df = None  # Lưu trữ DataFrame sau khi query

    def query_purchase_history(self):
        """
        Thực hiện truy vấn lấy toàn bộ dữ liệu từ bảng 'transaction'
        Sau khi tiền xử lý, bảng này có InvoiceDate (DATETIME) và TotalSale.
        """
        try:
            # Query tất cả dữ liệu từ bảng 'transaction'
            # Sử dụng các cột quan trọng (đã tiền xử lý)
            sql = "SELECT InvoiceNo, InvoiceDate, TotalSale, CustomerID, Country FROM transaction"
            self.df = self.connector.queryDataset(sql)

            # Đảm bảo các cột Date và Sale là đúng kiểu dữ liệu
            if self.df is not None and not self.df.empty:
                # Chuyển đổi TotalSale sang số thực (nếu chưa phải)
                self.df['TotalSale'] = pd.to_numeric(self.df['TotalSale'], errors='coerce')
                # Tự động loại bỏ các dòng có TotalSale là NaN sau khi xử lý (dù đã tiền xử lý, vẫn làm để an toàn)
                self.df.dropna(subset=['TotalSale'], inplace=True)

            return self.df
        except Exception:
            traceback.print_exc()
            return None

    # --- Yêu cầu 1: InvoiceNo có giá trị lớn nhất ---
    def getMaxInvoiceNo(self):
        """
        Tìm InvoiceNo có tổng giá trị (TotalSale) lớn nhất.
        """
        try:
            if self.df is None or self.df.empty:
                self.query_purchase_history()

            # Tính tổng doanh số theo từng InvoiceNo
            df_sales = self.df.groupby('InvoiceNo')['TotalSale'].sum().reset_index(name='TotalInvoiceSale')

            # Tìm dòng có TotalInvoiceSale lớn nhất
            max_sale_row = df_sales.loc[df_sales['TotalInvoiceSale'].idxmax()]

            # Trả về dưới dạng DataFrame 1 dòng
            result_df = pd.DataFrame([max_sale_row])
            return result_df[['InvoiceNo', 'TotalInvoiceSale']]

        except Exception:
            traceback.print_exc()
            return None

    # --- Yêu cầu 2: TOP N CustomerID có giá trị giao dịch lớn nhất (T1 tới T2) ---
    def getTopNCustomersBySale(self, N: int, T1: str, T2: str):
        """
        Tìm Top N Customer có tổng TotalSale lớn nhất trong khoảng thời gian T1 - T2.
        T1, T2 là chuỗi dạng ISO format (YYYY-MM-DD).
        """
        try:
            if self.df is None or self.df.empty:
                self.query_purchase_history()

            # Lọc dữ liệu theo thời gian (InvoiceDate là DATETIME)
            df_filtered = self.df[(self.df['InvoiceDate'] >= T1) & (self.df['InvoiceDate'] <= T2)]

            # Nhóm theo CustomerID và tính tổng doanh thu
            df_top = df_filtered.groupby('CustomerID')['TotalSale'].sum().reset_index(name='TotalCustomerSale')

            # Sắp xếp và lấy Top N
            df_top = df_top.sort_values(by='TotalCustomerSale', ascending=False).head(N)

            return df_top[['CustomerID', 'TotalCustomerSale']]

        except Exception:
            traceback.print_exc()
            return None

    # --- Yêu cầu 3: Chart phân bố đơn hàng theo năm ở các quốc gia ---
    def getCountryYearDistribution(self):
        """
        Tính số lượng đơn hàng (distinct InvoiceNo) theo Quốc gia và Năm.
        """
        try:
            if self.df is None or self.df.empty:
                self.query_purchase_history()

            # Rất quan trọng: Xử lý InvoiceDate để lấy Năm
            self.df['Year'] = pd.to_datetime(self.df['InvoiceDate']).dt.year

            # Đếm số lượng InvoiceNo duy nhất cho mỗi cặp (Country, Year)
            df_country_year = self.df.groupby(['Country', 'Year'])['InvoiceNo'].nunique().reset_index(name='NumOrders')

            return df_country_year

        except Exception:
            traceback.print_exc()
            return None