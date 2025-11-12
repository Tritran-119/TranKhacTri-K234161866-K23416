# python -m pip install scikit-learn
import pickle
import traceback
import os


class FileUtil:

    @staticmethod
    def saveModel(model, filename):
        """
        Lưu đối tượng mô hình (model object) vào ổ đĩa.
        """
        try:
            # Đảm bảo thư mục tồn tại (nếu cần thiết cho Asset/...)
            dirname = os.path.dirname(filename)
            if dirname and not os.path.exists(dirname):
                os.makedirs(dirname)

            with open(filename, 'wb') as file:
                pickle.dump(model, file)
            return True
        except:
            traceback.print_exc()
            return False

    @staticmethod
    def loadModel(filename):
        """
        Tải đối tượng mô hình (model object) từ ổ đĩa.
        """
        try:
            with open(filename, 'rb') as file:
                model = pickle.load(file)
            return model
        except:
            traceback.print_exc()
            return None