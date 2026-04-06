import mysql.connector
from pymongo import MongoClient
from config import Config
from contextlib import contextmanager

class DatabaseManager:
    def __init__(self):
        self.mysql_config = {
            'host': Config.MYSQL_HOST,
            'user': Config.MYSQL_USER,
            'password': Config.MYSQL_PASSWORD,
            'database': Config.MYSQL_DB
        }
        self.mongo_client = MongoClient(Config.MONGO_URI)
        self.mongo_db = self.mongo_client[Config.MONGO_DB]
    
    @contextmanager
    def get_mysql_connection(self):
        conn = mysql.connector.connect(**self.mysql_config)
        try:
            yield conn
        finally:
            conn.close()
    
    def get_mongo_collection(self, collection_name):
        return self.mongo_db[collection_name]

db_manager = DatabaseManager()