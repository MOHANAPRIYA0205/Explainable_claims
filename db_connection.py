import pymysql
from pymysql import cursors
from app.config import Config
import logging

logger = logging.getLogger(__name__)

class Database:
    """Database connection handler"""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance
    
    def connect(self):
        """Establish database connection"""
        try:
            if self._connection is None or not self._connection.open:
                self._connection = pymysql.connect(
                    host=Config.DB_HOST,
                    user=Config.DB_USER,
                    password=Config.DB_PASSWORD,
                    database=Config.DB_NAME,
                    port=Config.DB_PORT,
                    charset='utf8mb4',
                    cursorclass=cursors.DictCursor,
                    autocommit=True
                )
                logger.info("Database connection established successfully")
            return self._connection
        except pymysql.Error as e:
            logger.error(f"Database connection error: {str(e)}")
            raise Exception(f"Failed to connect to database: {str(e)}")
    
    def get_connection(self):
        """Get active database connection"""
        if self._connection is None or not self._connection.open:
            self.connect()
        return self._connection
    
    def execute_query(self, query, params=None):
        """Execute SELECT query"""
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                result = cursor.fetchall()
                return result
        except pymysql.Error as e:
            logger.error(f"Query execution error: {str(e)}")
            raise Exception(f"Database query failed: {str(e)}")
    
    def execute_single(self, query, params=None):
        """Execute SELECT query and return single row"""
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                result = cursor.fetchone()
                return result
        except pymysql.Error as e:
            logger.error(f"Query execution error: {str(e)}")
            raise Exception(f"Database query failed: {str(e)}")
    
    def execute_insert(self, query, params=None):
        """Execute INSERT query and return inserted ID"""
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                connection.commit()
                return cursor.lastrowid
        except pymysql.Error as e:
            connection.rollback()
            logger.error(f"Insert error: {str(e)}")
            raise Exception(f"Database insert failed: {str(e)}")
    
    def execute_update(self, query, params=None):
        """Execute UPDATE query"""
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                connection.commit()
                return cursor.rowcount
        except pymysql.Error as e:
            connection.rollback()
            logger.error(f"Update error: {str(e)}")
            raise Exception(f"Database update failed: {str(e)}")
    
    def close(self):
        """Close database connection"""
        if self._connection and self._connection.open:
            self._connection.close()
            self._connection = None
            logger.info("Database connection closed")

# Singleton instance
db = Database()
