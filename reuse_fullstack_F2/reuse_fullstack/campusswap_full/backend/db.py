import mysql.connector
from flask import current_app, g


def get_db():
    """Return a MySQL connection, reusing one per request."""
    if "db" not in g:
        cfg = current_app.config
        g.db = mysql.connector.connect(
            host=cfg["MYSQL_HOST"],
            port=cfg["MYSQL_PORT"],
            user=cfg["MYSQL_USER"],
            password=cfg["MYSQL_PASSWORD"],
            database=cfg["MYSQL_DB"],
            autocommit=False,
        )
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None and db.is_connected():
        db.close()


def init_db():
    """Create database and tables if they don't exist."""
    from app import app

    # First connect without specifying the database to create it
    cfg = app.config
    conn = mysql.connector.connect(
        host=cfg["MYSQL_HOST"],
        port=cfg["MYSQL_PORT"],
        user=cfg["MYSQL_USER"],
        password=cfg["MYSQL_PASSWORD"],
    )
    cursor = conn.cursor()

    db_name = cfg["MYSQL_DB"]
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    cursor.execute(f"USE `{db_name}`;")

    # ── Users table ────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            roll_no    VARCHAR(20) NOT NULL UNIQUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB;
    """)

    # ── Items table ────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            name        VARCHAR(120) NOT NULL,
            category    VARCHAR(60)  NOT NULL,
            description TEXT         NOT NULL,
            price       DECIMAL(10,2) NOT NULL,
            cond        ENUM('New','Good','Fair') NOT NULL,
            contact     VARCHAR(120) NOT NULL,
            seller      VARCHAR(20)  NOT NULL,
            image VARCHAR(255),
            status      ENUM('available','pending-sold','sold') DEFAULT 'available',
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (seller) REFERENCES users(roll_no) ON DELETE CASCADE
        ) ENGINE=InnoDB;
    """)
    # ✅ Ensure image column exists (SAFE FIX)
    try:
        cursor.execute("ALTER TABLE items ADD COLUMN image VARCHAR(255);")
    except:
        pass
    # ── Notifications table ────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id           INT AUTO_INCREMENT PRIMARY KEY,
            item_id      INT NOT NULL,
            item_name    VARCHAR(120) NOT NULL,
            seller       VARCHAR(20)  NOT NULL,
            resolved     TINYINT(1)   DEFAULT 0,
            resolved_as  VARCHAR(20)  DEFAULT NULL,
            created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
            resolved_at  DATETIME DEFAULT NULL,
            FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
        ) ENGINE=InnoDB;
    """)
    # cursor.execute("ALTER TABLE items ADD COLUMN image VARCHAR(255);")
    conn.commit()
    cursor.close()
    conn.close()
    print(f"✅  Database '{db_name}' ready.")


def register_teardown(app):
    app.teardown_appcontext(close_db)
