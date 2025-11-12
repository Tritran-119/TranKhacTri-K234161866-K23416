from enum import Enum

class ChartType(Enum):
    """
    Định nghĩa các loại biểu đồ
    """
    PieChart = 1
    LinePlotChart = 2
    BarChart = 3
    BarPlot = 4
    MultiBarChart = 5
    ScatterPlot = 6
    KMeansScatterPlot = 7 # Thêm kiểu cho K-Means
    ElbowChart = 8 # Thêm kiểu cho Elbow Method