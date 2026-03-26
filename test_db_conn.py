import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Root',
    'db': 'depart',
    'charset': 'utf8mb4'
}


try:
    conn = pymysql.connect(host=DB_CONFIG['host'], user=DB_CONFIG['user'], password=DB_CONFIG['password'])
    print("Connection successful!")
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")
