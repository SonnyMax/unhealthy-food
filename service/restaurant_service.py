from flask import session

from database.database import get_db

class RestaurantService:

    @staticmethod
    def get_all():
        db = get_db()

        sql = '''
            SELECT id, name, description, is_approved, address, phone, commission_rate 
            FROM restaurant 
            WHERE is_approved = 1
        '''

        return db.execute(sql).fetchall()

    @staticmethod
    def get_by_id(id):
        db = get_db()

        sql = '''
            SELECT id, name, description, is_approved, address, phone, commission_rate 
            FROM restaurant 
            WHERE id = ?
        '''
        arguments = [id]

        return db.execute(sql, arguments).fetchone()

    @staticmethod
    def get_by_owner_id():
        db = get_db()

        sql = '''
            SELECT id, name, description, is_approved, address, phone, commission_rate 
            FROM restaurant 
            WHERE owner_id = ?
        '''

        arguments = [session['user_id'] if session.get('user_id') is not None else None]
        return db.execute(sql, arguments).fetchone()