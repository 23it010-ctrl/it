import pymysql

passwords = ['', 'password', 'root', 'vicky1234', 'vicky', 'vicky@123', 'swathi', 'swathi123', 'root123', '1234', '12345678']
for pwd in passwords:
    try:
        conn = pymysql.connect(host='localhost', user='root', password=pwd)
        print(f"Success! Password for 'root' is: '{pwd}'")
        conn.close()
        break
    except Exception as e:
        print(f"Failed for password '{pwd}': {e}")
