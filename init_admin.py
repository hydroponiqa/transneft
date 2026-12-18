import os
from urllib.parse import urlparse, unquote
from werkzeug.security import generate_password_hash
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def connect_db():
    url = os.getenv("DATABASE_URL") or os.getenv("MYSQL_URL")
    if url:
        p = urlparse(url)
        return mysql.connector.connect(host=p.hostname, port=p.port or 3306, user=unquote(p.username or ""), password=unquote(p.password or ""), database=(p.path or "/").lstrip("/"), connection_timeout=15)
    return mysql.connector.connect(host=os.getenv("DB_HOST") or os.getenv("MYSQLHOST") or "127.0.0.1", port=int(os.getenv("DB_PORT") or os.getenv("MYSQLPORT") or "3306"), user=os.getenv("DB_USER") or os.getenv("MYSQLUSER") or "transneft_app", password=os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD") or "", database=os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE") or "transneft_prikamye", connection_timeout=15)

password = os.getenv("ADMIN_INITIAL_PASSWORD")
if not password or len(password) < 12:
    raise SystemExit("Set ADMIN_INITIAL_PASSWORD to a strong password of at least 12 characters in hosting environment variables.")
conn = connect_db()
try:
    cur = conn.cursor()
    cur.execute("UPDATE users SET password_hash=%s, is_active=1 WHERE username='admin'", (generate_password_hash(password),))
    if cur.rowcount == 0:
        raise SystemExit("Admin user not found. Import sql/01_schema_and_data_hosting.sql first.")
    conn.commit()
    print("Admin password initialized successfully. Remove ADMIN_INITIAL_PASSWORD from environment variables after use.")
finally:
    conn.close()
