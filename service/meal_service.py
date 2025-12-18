
from click import argument

from database.database import get_db
from service.image_service import ImageService


class MealService:
    @staticmethod
    def get_all(restaurant_id):
        db = get_db()
        cursor = db.cursor()

        sql = '''
            SELECT id, name, description, price, is_available, is_special, valid_from, valid_to, image
            FROM meal
            WHERE restaurant = ?
        '''

        arguments = [restaurant_id]

        meals = cursor.execute(sql, arguments).fetchall()
        return meals if meals else []

    @staticmethod
    def get_by_id(id):
        db = get_db()
        cursor = db.cursor()

        sql = '''
            SELECT id, name, description, price, is_available, is_special, valid_from, valid_to, image, restaurant
            FROM meal 
            WHERE id = ?
        '''
        arguments = [id]

        meal = cursor.execute(sql, arguments).fetchone()
        return meal if meal else None


    @staticmethod
    def create_meal(restaurant_id, name, description, price, is_available, is_special, valid_from, valid_to, image):
        db = get_db()
        ImageService.add_image_to_db(image)
        image_id = ImageService.get_image_id_from_db(image.filename, image.mimetype)

        sql = '''
            INSERT INTO meal (restaurant, name, description, price, is_available, is_special, valid_from, valid_to, image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        arguments = [restaurant_id, name, description, price, is_available, is_special, valid_from, valid_to, image_id]

        db.execute(sql, arguments)
        db.commit()

    @staticmethod
    def update_meal(meal_id, name, description, price, is_available, is_special, valid_from, valid_to, image):
        db = get_db()

        ImageService.add_image_to_db(image)
        image_id = ImageService.get_image_id_from_db(image.filename, image.mimetype)

        sql = '''
            UPDATE meal 
            SET name = ?, description = ?, price = ?, is_available = ?, is_special = ?, valid_from = ?, valid_to = ?, image = ?
            WHERE id = ?
        '''
        arguments = [name, description, price, is_available, is_special, valid_from, valid_to, image_id, meal_id]

        db.execute(sql, arguments)
        db.commit()

    @staticmethod
    def delete_meal(meal_id):
        db = get_db()
        cursor = db.cursor()

        sql = 'DELETE FROM meal WHERE id = ?'
        arguments = [meal_id]

        cursor.execute(sql, arguments)
        db.commit()

    @staticmethod
    def update_meal_availability(meal_id, is_available):
        db = get_db()
        cursor = db.cursor()

        sql = 'UPDATE meal SET is_available = ? WHERE id = ?'
        arguments = [is_available, meal_id]

        cursor.execute(sql, arguments)
        db.commit()


    @staticmethod
    def get_all_special():
        db = get_db()

        sql = '''
            select * from meal where is_special = 1 and is_available = 1
        '''

        return db.execute(sql).fetchall()