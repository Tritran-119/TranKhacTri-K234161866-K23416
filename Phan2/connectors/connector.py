# python -m pip install mysql-connector-python pandas
import mysql.connector
import traceback
import pandas as pd

class Connector:
    def __init__(self, server="localhost", port=3306, database="um3la", username="root", password="@Obama123"):
        self.server = server
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.conn = None

    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host=self.server,
                port=self.port,
                database=self.database,
                user=self.username,
                password=self.password)
            return self.conn
        except:
            self.conn = None
            traceback.print_exc()
        return None

    def disConnect(self):
        if self.conn is not None:
            self.conn.close()

    def queryDataset(self, sql):
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql)
            df = pd.DataFrame(cursor.fetchall())
            if not df.empty:
                df.columns = cursor.column_names
            cursor.close()
            return df
        except:
            traceback.print_exc()
        return None

    def getTablesName(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("Show tables;")
            results = cursor.fetchall()
            tablesName = []
            for item in results:
                tablesName.append([tableName for tableName in item][0])
            cursor.close()
            return tablesName
        except:
            traceback.print_exc()
        return None

    def fetchone(self, sql, val):
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, val)
            dataset = cursor.fetchone()
            cursor.close()
            return dataset
        except:
            traceback.print_exc()
        return None

    def fetchall(self, sql, val):
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, val)
            dataset = cursor.fetchall()
            cursor.close()
            return dataset
        except:
            traceback.print_exc()
        return None

    def insert_one(self, sql, val):
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, val)
            self.conn.commit()
            result = cursor.rowcount
            cursor.close()
            return result
        except:
            traceback.print_exc()
        return -1 # Trả về -1 nếu lỗi

    def update_or_delete_one(self, sql, val):
        # Hàm này dùng cho Update/Delete, logic giống insert
        return self.insert_one(sql, val)