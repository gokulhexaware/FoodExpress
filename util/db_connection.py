import pyodbc
from util.property_util import PropertyUtil
from exception.food_express_errors import DataAccessError
class DBConnection:
    connection = None
    @staticmethod
    def get_connection():
        if DBConnection.connection is None:
            try:
                DBConnection.connection = pyodbc.connect(PropertyUtil.get_property_string(), autocommit=False)
            except pyodbc.Error as e:
                raise DataAccessError(f"Could not connect to the database: {e}") from e
        return DBConnection.connection
    @staticmethod
    def close_connection():
        if DBConnection.connection is not None:
            try:
                DBConnection.connection.close()
            finally:
                DBConnection.connection = None
