import hashlib

from database.database import get_db


class ImageService:
    @staticmethod
    def check_image_exists(image):
        db = get_db()
        image_data = image.read()
        image.seek(0)

        sql = '''
            SELECT * FROM images WHERE name = ? OR data = ?
        '''

        arguments = [image.filename, image_data]
        result = db.execute(sql, arguments).fetchone()
        return result['id'] if result else None

    @staticmethod
    def add_image_to_db(image):
        existing_image_id = ImageService.check_image_exists(image)
        if existing_image_id:
            return existing_image_id

        db = get_db()
        sql = '''
            INSERT INTO images (name, data, mimetype) VALUES (?, ?, ?)
        '''

        arguments = [image.filename, image.read(), image.mimetype]
        db.execute(sql, arguments)
        db.commit()

    @staticmethod
    def get_image_id_from_db(name, mimetype):
        db = get_db()

        sql = '''
                SELECT id FROM images WHERE name = ? AND mimetype = ?
            '''

        arguments = [name, mimetype]
        return db.execute(sql, arguments).fetchone()[0]

    @staticmethod
    def get_image_by_id(image_id):
        db = get_db()

        sql = '''
            SELECT name, data, mimetype FROM images WHERE id = ?
        '''

        arguments = [image_id]
        return db.execute(sql, arguments).fetchone()