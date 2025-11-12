import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd


class ChartHandle:

    def visualizeMatplotlibFigure(self, figure, canvas, new_figure, title="Biểu đồ"):
        """
        Hàm chung để hiển thị một Figure đã tạo (ví dụ: Elbow Method)
        """
        figure.clear()

        # Tạo trục mới trên figure chính
        ax_main = figure.add_subplot(111)

        # Giả định: new_figure chỉ có 1 trục (phổ biến trong Elbow)
        lines = new_figure.gca().lines
        if lines:
            ax_main.plot(lines[0].get_xdata(), lines[0].get_ydata(), marker='o', label='Inertia')

        ax_main.set_title(title)
        ax_main.set_xlabel('Số cụm (K)')
        ax_main.set_ylabel('Inertia (SSE)')
        ax_main.grid()
        ax_main.legend()

        plt.close(new_figure)  # Đóng figure tạm thời
        canvas.draw()

    def visualizeMultiBarChart(self, figure, canvas, df, columnX, columnY, hueColumn, title):
        """
        Vẽ biểu đồ Bar Plot/Count Plot (ví dụ: Phân bố Đơn hàng theo Năm và Quốc gia)
        """
        figure.clear()
        ax = figure.add_subplot(111)
        ax.ticklabel_format(useOffset=False, style="plain")
        ax.grid()

        # Đảm bảo cột năm (Year) là kiểu chuỗi cho việc hiển thị trục X
        df[columnX] = df[columnX].astype(str)

        # Dùng Barplot vì df_country_year đã được tính tổng (NumOrders)
        sns.barplot(data=df, x=columnX, y=columnY, hue=hueColumn, ax=ax)

        ax.set_title(title)
        ax.set_xlabel(columnX)
        ax.set_ylabel(columnY)
        ax.legend(title=hueColumn)
        canvas.draw()

    def visualizeScatterPlotKMeans(self, figure, canvas, df, columnX, columnY, hueColumn, title):
        """
        Vẽ Scatter Plot cho K-Means (sử dụng 2 features đã log: Frequency vs Monetary)
        """
        figure.clear()
        ax = figure.add_subplot(111)
        ax.ticklabel_format(useOffset=False, style="plain")
        ax.grid()

        # Cluster là cột phân loại (Hue)
        sns.scatterplot(data=df, x=columnX, y=columnY, hue=hueColumn, palette='viridis', style=hueColumn, s=100, ax=ax)

        ax.set_title(title)
        ax.set_xlabel('Log Tần suất (Frequency)')
        ax.set_ylabel('Log Tổng chi tiêu (Monetary)')
        ax.legend(title='Cluster')
        canvas.draw()