import threading
import pyodbc
from exception.food_express_errors import DataAccessError
class DatabaseContext:
    lock = threading.RLock()
    def __init__(self, connection):
        self.connection = connection
    def fetch_all(self, sql, params=()):
        with DatabaseContext.lock:
            cursor = self.connection.cursor()
            try:
                cursor.execute(sql, params)
                return cursor.fetchall()
            except pyodbc.Error as e:
                raise DataAccessError(f"Database read failed: {e}") from e
            finally:
                cursor.close()
    def fetch_one(self, sql, params=()):
        rows = self.fetch_all(sql, params)
        return rows[0] if rows else None
    def execute(self, sql, params=()):
        with DatabaseContext.lock:
            cursor = self.connection.cursor()
            try:
                cursor.execute(sql, params)
                return cursor.rowcount
            except pyodbc.Error as e:
                raise DataAccessError(f"Database update failed (constraint or reference problem): {e}") from e
            finally:
                cursor.close()
    def insert(self, sql, params=()):
        with DatabaseContext.lock:
            cursor = self.connection.cursor()
            try:
                cursor.execute(sql, params)
                return int(cursor.fetchone()[0])
            except pyodbc.Error as e:
                raise DataAccessError(f"Database insert failed (constraint or reference problem): {e}") from e
            finally:
                cursor.close()
    def run_in_transaction(self, work):
        with DatabaseContext.lock:
            try:
                result = work(self)
                self.connection.commit()
                return result
            except Exception:
                self.connection.rollback()
                raise
