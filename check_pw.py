import pymysql

for p in ['', 'root', 'Root', 'password', 'tiger']:
    try:
        conn = pymysql.connect(host='localhost', user='root', password=p)
        print("SUCCESS:", p)
        conn.close()
    except Exception as e:
        pass
