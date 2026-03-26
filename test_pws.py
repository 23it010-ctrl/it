import pymysql

try:
    conn = pymysql.connect(host='localhost', user='root', password='')
    print("Connection successful with empty password!")
    conn.close()
except Exception as e:
    print(f"Connection failed with empty password: {e}")

try:
    conn = pymysql.connect(host='localhost', user='root', password='password')
    print("Connection successful with 'password'!")
    conn.close()
except Exception as e:
    print(f"Connection failed with 'password': {e}")
