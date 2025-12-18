import hashlib

from flask import session

import config
from database.database import get_db


class UserService:

    @staticmethod
    def verify(login, password):
        db = get_db()
        hashed_password = hashlib.sha256(f'{password}{config.PASSWORD_SALT}'.encode())
        # print(hashed_password.hexdigest())

        sql = '''
            SELECT u.id, u.username, r.name
            FROM users u
            JOIN user_role r ON u.user_role = r.id
            WHERE u.username = ? AND u.password = ?
        '''
        arguments = [login, hashed_password.hexdigest()]

        user = db.execute(sql, arguments).fetchone()

        return user if user else None

    @staticmethod
    def get_user_by_id(user_id):
        db = get_db()

        sql = '''
            SELECT u.id, u.username, u.email, u.phone, u.address
            FROM users u
            JOIN user_role r ON u.user_role = r.id
            WHERE u.id = ?
        '''
        arguments = [user_id]

        user = db.execute(sql, arguments).fetchone()

        return user if user else None

    @staticmethod
    def create_user(data):
        db = get_db()
        hashed_password = hashlib.sha256(f'{data["password"]}{config.PASSWORD_SALT}'.encode())

        sql = '''
            INSERT INTO users (username, email, phone, address, password, user_role)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        arguments = [data['username'], data['email'], data['phone'], data['address'], hashed_password.hexdigest(), 2]

        db.execute(sql, arguments)
        db.commit()


    @staticmethod
    def edit_user(data, user_id):
        db = get_db()

        sql = '''
            UPDATE users
            SET username = ?, email = ?, phone = ?, address = ?
            WHERE id = ?
        '''
        arguments = [data['username'], data['email'], data['phone'], data['address'], user_id]

        session['username'] = data['username']

        db.execute(sql, arguments)
        db.commit()

    @staticmethod
    def change_password(data, user_id):
        db = get_db()
        old_hashed_password = hashlib.sha256(f'{data["old_password"]}{config.PASSWORD_SALT}'.encode())
        new_hashed_password = hashlib.sha256(f'{data["new_password"]}{config.PASSWORD_SALT}'.encode())

        pass_check = '''
            select password from users where id = ?
        '''

        arguments = [user_id]
        db.execute(pass_check, arguments)

        if db.execute(pass_check, arguments).fetchone()[0] != old_hashed_password.hexdigest():
            return False

        else:
            sql = '''
                UPDATE users
                SET password = ?
                WHERE id = ?
            '''
            arguments = [new_hashed_password.hexdigest(), user_id]
            db.execute(sql, arguments)
            db.commit()
            return True


    @staticmethod
    def become_courier(user_id):
        db = get_db()

        sql = '''
            UPDATE users
            SET wannabe_courier = 1
            WHERE id = ?
        '''
        arguments = [user_id]

        db.execute(sql, arguments)
        db.commit()


    @staticmethod
    def become_restaurant(data):
        db = get_db()

        sql = '''
            INSERT INTO restaurant (name, description, address, phone, commission_rate, owner_id, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        '''
        arguments = [data['name'], data['description'], data['address'], data['phone'], data['commission_rate'], session['user_id'], 0]

        db.execute(sql, arguments)
        db.commit()