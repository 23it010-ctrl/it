import pymysql, json

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASS = 'tiger'
DB_NAME = 'depart'


TABLES = [
    # 1. users – no dependencies
    ("""
    CREATE TABLE users (
        id          VARCHAR(50)  PRIMARY KEY,
        name        VARCHAR(100) NOT NULL,
        email       VARCHAR(100) NOT NULL UNIQUE,
        password    VARCHAR(255) NOT NULL,
        role        VARCHAR(20)  NOT NULL DEFAULT 'student',
        roll_no     VARCHAR(50),
        department  VARCHAR(100),
        year        VARCHAR(30),
        photo       VARCHAR(255) DEFAULT 'default_avatar.png',
        mobile      VARCHAR(20),
        age         VARCHAR(10),
        approved    TINYINT(1)   NOT NULL DEFAULT 0,
        status      VARCHAR(20)  NOT NULL DEFAULT 'pending',
        created_at  DATETIME     DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "users"),

    # 2. student_profiles – depends on users
    ("""
    CREATE TABLE student_profiles (
        profile_id  INT AUTO_INCREMENT PRIMARY KEY,
        user_id     VARCHAR(50) NOT NULL UNIQUE,
        bio         TEXT,
        address     TEXT,
        skills      VARCHAR(500),
        github      VARCHAR(255),
        linkedin    VARCHAR(255),
        cgpa        VARCHAR(10),
        updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "student_profiles"),

    # 3. faculty_profiles – depends on users
    ("""
    CREATE TABLE faculty_profiles (
        profile_id      INT AUTO_INCREMENT PRIMARY KEY,
        user_id         VARCHAR(50) NOT NULL UNIQUE,
        faculty_id      VARCHAR(50),
        faculty_role    VARCHAR(100),
        specialization  VARCHAR(255),
        bio             TEXT,
        linkedin        VARCHAR(255),
        updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "faculty_profiles"),

    # 4. admin_approvals – depends on users
    ("""
    CREATE TABLE admin_approvals (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        user_id     VARCHAR(50) NOT NULL,
        action      VARCHAR(20) NOT NULL,
        admin_id    VARCHAR(50),
        remarks     VARCHAR(255),
        actioned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "admin_approvals"),

    # 5. login_sessions – depends on users
    ("""
    CREATE TABLE login_sessions (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        user_id     VARCHAR(50) NOT NULL,
        ip_address  VARCHAR(45),
        user_agent  VARCHAR(500),
        logged_in   DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "login_sessions"),

    # 6. news – standalone
    ("""
    CREATE TABLE news (
        id        VARCHAR(50)  PRIMARY KEY,
        title     VARCHAR(255) NOT NULL,
        content   TEXT,
        category  VARCHAR(50)  DEFAULT 'General',
        image     VARCHAR(255),
        date      VARCHAR(50)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "news"),

    # 7. notes – standalone
    ("""
    CREATE TABLE notes (
        id           VARCHAR(50)  PRIMARY KEY,
        title        VARCHAR(255) NOT NULL,
        subject      VARCHAR(100),
        filename     VARCHAR(255),
        uploaded_by  VARCHAR(100),
        date         DATETIME
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "notes"),

    # 8. achievements – standalone
    ("""
    CREATE TABLE achievements (
        id           VARCHAR(50)  PRIMARY KEY,
        title        VARCHAR(255) NOT NULL,
        description  TEXT,
        image        VARCHAR(255),
        uploaded_by  VARCHAR(100),
        date         VARCHAR(50)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "achievements"),

    # 9. settings – standalone
    ("""
    CREATE TABLE settings (
        site_id     VARCHAR(50) PRIMARY KEY,
        config_data MEDIUMTEXT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """, "settings"),
]

def setup():
    try:
        print(f"[*] Connecting to MySQL at {DB_HOST} as {DB_USER}...")
        # Connect initially without a database name to create one
        conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                               charset='utf8mb4', autocommit=True)
        cursor = conn.cursor()
        
        print(f"[*] Disabling foreign key checks and dropping database '{DB_NAME}'...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        cursor.execute(f"DROP DATABASE IF EXISTS `{DB_NAME}`;")
        
        print(f"[*] Creating fresh database '{DB_NAME}'...")
        cursor.execute(f"CREATE DATABASE `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.execute(f"USE `{DB_NAME}`;")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

        for sql, name in TABLES:
            try:
                cursor.execute(sql)
                print(f"  [OK] Table '{name}' created.")
            except Exception as e:
                print(f"  [ERROR] Table '{name}': {e}")
                raise e

        print("\n[SUCCESS] MySQL Database 'depart' initialized perfectly!")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"\n[CRITICAL ERROR] Setup failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    setup()
