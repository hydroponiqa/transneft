import os
from getpass import getpass
from urllib.parse import urlparse, unquote

import mysql.connector
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()


def connect_db():
    url = os.getenv('DATABASE_URL') or os.getenv('MYSQL_URL')
    if url:
        parsed = urlparse(url)
        return mysql.connector.connect(
            host=parsed.hostname,
            port=parsed.port or 3306,
            user=unquote(parsed.username or ''),
            password=unquote(parsed.password or ''),
            database=(parsed.path or '/').lstrip('/'),
            connection_timeout=15,
        )
    return mysql.connector.connect(
        host=os.getenv('DB_HOST') or os.getenv('MYSQLHOST') or '127.0.0.1',
        port=int(os.getenv('DB_PORT') or os.getenv('MYSQLPORT') or '3306'),
        user=os.getenv('DB_USER') or os.getenv('MYSQLUSER') or 'transneft_app',
        password=os.getenv('DB_PASSWORD') or os.getenv('MYSQLPASSWORD') or '',
        database=os.getenv('DB_NAME') or os.getenv('MYSQLDATABASE') or 'transneft_prikamye',
        connection_timeout=15,
    )


def main():
    print('Создание пользователя системы «Транснефть – Прикамье»')
    username = input('Логин нового пользователя: ').strip()
    if not username:
        raise SystemExit('Логин не может быть пустым.')

    print('\nРоль: 2 — Оператор; 3 — Просмотр')
    role_id = input('Выберите роль (2/3): ').strip()
    if role_id not in {'2', '3'}:
        raise SystemExit('Можно выбрать только 2 или 3.')

    password = getpass('Пароль (не менее 12 символов): ')
    if len(password) < 12:
        raise SystemExit('Пароль должен содержать не менее 12 символов.')
    confirm = getpass('Повторите пароль: ')
    if password != confirm:
        raise SystemExit('Пароли не совпадают.')

    conn = connect_db()
    try:
        cur = conn.cursor()
        cur.execute('SELECT user_id FROM users WHERE username=%s', (username,))
        if cur.fetchone():
            raise SystemExit('Пользователь с таким логином уже существует.')
        cur.execute(
            'INSERT INTO users (employee_id, role_id, username, password_hash, is_active) VALUES (NULL, %s, %s, %s, 1)',
            (int(role_id), username, generate_password_hash(password)),
        )
        conn.commit()
        role_name = 'Оператор' if role_id == '2' else 'Просмотр'
        print(f'Пользователь «{username}» успешно создан. Роль: {role_name}.')
    finally:
        conn.close()


if __name__ == '__main__':
    main()
