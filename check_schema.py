import pymysql

def check():
    try:
        conn = pymysql.connect(host='localhost', user='root', password='Root', database='depart')
        cursor = conn.cursor()
        cursor.execute("DESCRIBE users")

        columns = cursor.fetchall()
        for col in columns:
            print(col)
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check()
