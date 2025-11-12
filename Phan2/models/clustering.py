import pandas as pd
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist
import numpy as np
from connectors.connector import Connector
import traceback
import matplotlib.pyplot as plt


class Clustering:
    def __init__(self, connector: Connector):
        self.connector = connector
        self.df_features = None  # DataFrame chứa các features (CustomerID, Frequency, Monetary)
        self.trained_model = None
        self.X = None  # Dữ liệu đã chuẩn hóa (Standardized data)

    def _prepare_data(self):
        """
        Bước 1: Chuẩn hóa dữ liệu từ bảng transaction thành Features cho K-Means.
        Features: Frequency (Tần suất mua), Monetary (Tổng chi tiêu).
        """
        try:
            # 1. Lấy dữ liệu giao dịch đã tiền xử lý (TotalSale, CustomerID)
            sql = "SELECT CustomerID, TotalSale, InvoiceNo FROM transaction WHERE CustomerID IS NOT NULL AND TotalSale > 0"
            df = self.connector.queryDataset(sql)

            if df is None or df.empty:
                return None

            df['TotalSale'] = pd.to_numeric(df['TotalSale'], errors='coerce')
            df.dropna(subset=['TotalSale'], inplace=True)

            # 2. Tính Tần suất (Frequency): Số InvoiceNo duy nhất/CustomerID
            df_freq = df.groupby('CustomerID')['InvoiceNo'].nunique().reset_index(name='Frequency')

            # 3. Tính Tổng chi tiêu (Monetary): Tổng TotalSale/CustomerID
            df_monetary = df.groupby('CustomerID')['TotalSale'].sum().reset_index(name='Monetary')

            # 4. Gộp Features
            self.df_features = pd.merge(df_freq, df_monetary, on='CustomerID')

            # 5. Lọc và chuẩn hóa (Chuẩn hóa log để phân cụm tốt hơn)
            self.df_features = self.df_features[
                (self.df_features['Frequency'] > 0) & (self.df_features['Monetary'] > 0)]
            self.df_features['Monetary_log'] = np.log1p(self.df_features['Monetary'])
            self.df_features['Frequency_log'] = np.log1p(self.df_features['Frequency'])

            # Dữ liệu X chỉ chứa các features đã log
            self.X = self.df_features[['Frequency_log', 'Monetary_log']].values
            return self.df_features

        except Exception:
            traceback.print_exc()
            return None

    def find_optimal_k(self):
        """
        Thực hiện Elbow Method để tìm K tối ưu và trả về hình ảnh biểu đồ Elbow.
        """
        df = self._prepare_data()
        if df is None or self.X is None:
            return None, "Không thể chuẩn bị dữ liệu cho Elbow Method."

        inertia = []
        K_range = range(1, 11)

        for k in K_range:
            kmeans = KMeans(n_clusters=k, init='k-means++', max_iter=300, random_state=42, n_init=10)
            kmeans.fit(self.X)
            inertia.append(kmeans.inertia_)

        # Logic tìm điểm gãy (Elbow Point - Đây là logic phức tạp, ta dùng thủ công cho đơn giản)
        # Giả sử K tối ưu nằm ở khoảng 3-5

        # Trả về biểu đồ Elbow để hiển thị trên giao diện
        fig = plt.figure(figsize=(8, 6))
        plt.plot(K_range, inertia, 'o-')
        plt.title('Elbow Method: Tìm K tối ưu')
        plt.xlabel('Số cụm (K)')
        plt.ylabel('Inertia (SSE)')
        plt.grid()

        return fig, "Biểu đồ Elbow đã được tạo. Vui lòng quan sát để chọn K tối ưu (thường là 3-5)."

    def runKMeans(self, K: int):
        """
        Chạy thuật toán K-Means với K cụm do người dùng chọn.
        """
        df = self._prepare_data()
        if df is None or self.X is None:
            return None, "Không thể chuẩn bị dữ liệu để chạy K-Means."

        if K <= 1:
            return None, "Số cụm K phải lớn hơn 1."

        try:
            kmeans = KMeans(n_clusters=K, init='k-means++', max_iter=500, random_state=42, n_init=10)

            # Huấn luyện mô hình và gán nhãn cụm
            self.df_features['Cluster'] = kmeans.fit_predict(self.X)
            self.trained_model = kmeans

            # Tính toán tâm cụm và thống kê cơ bản
            cluster_summary = self.df_features.groupby('Cluster')[['Frequency', 'Monetary']].mean().reset_index()

            return self.df_features, cluster_summary

        except Exception:
            traceback.print_exc()
            return None, "Lỗi trong quá trình chạy thuật toán K-Means."

    def getCustomersInCluster(self, cluster_id):
        """
        Trả về DataFrame chứa CustomerID và các features trong cụm đã chọn.
        """
        if self.df_features is None:
            return None

        df_cluster = self.df_features[self.df_features['Cluster'] == cluster_id]

        # Trả về các cột hữu ích nhất cho người dùng
        return df_cluster[['CustomerID', 'Frequency', 'Monetary']]