import os
import re
class PropertyUtil:
    file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db.properties")
    @staticmethod
    def read_properties():
        props = {}
        if not os.path.exists(PropertyUtil.file_path):
            raise FileNotFoundError(f"Property file not found: {PropertyUtil.file_path}")
        with open(PropertyUtil.file_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    props[key.strip()] = value.strip()
        return props
    @staticmethod
    def get_property(key, default=""):
        return PropertyUtil.read_properties().get(key) or default
    @staticmethod
    def get_int(key, default):
        try:
            return int(PropertyUtil.get_property(key, str(default)))
        except ValueError:
            return default
    @staticmethod
    def find_driver():
        import pyodbc
        found = [d for d in pyodbc.drivers() if re.fullmatch(r"ODBC Driver \d+ for SQL Server", d)]
        if found:
            return sorted(found, key=lambda d: int(re.search(r"\d+", d).group()))[-1]
        return "SQL Server"
    @staticmethod
    def get_property_string():
        props = PropertyUtil.read_properties()
        server = props.get("hostname", "localhost")
        if props.get("port"):
            server += "," + props["port"]
        driver = props.get("driver") or PropertyUtil.find_driver()
        text = f"DRIVER={{{driver}}};SERVER={server};DATABASE={props.get('dbname', 'FoodExpressDB')};"
        if props.get("username"):
            text += f"UID={props['username']};PWD={props.get('password', '')};"
        else:
            text += "Trusted_Connection=yes;"
        return text + "TrustServerCertificate=yes;"
