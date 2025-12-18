from database.database import get_db
from flask import abort
from datetime import datetime
import random


class OrderService:
    @staticmethod
    def get_all_user_current_orders(user_id):
        db = get_db()

        sql = '''
            SELECT id, total_price, status, payment_method, delivery_address, created_at
            FROM orders WHERE user = ? and status != 'Delivered'
        '''
        arguments = [user_id]

        return db.execute(sql, arguments).fetchall()

    @staticmethod
    def get_all_user_historical_orders(user_id):
        db = get_db()

        sql = '''
            SELECT id, total_price, status, payment_method, delivery_address, created_at
            FROM orders WHERE user = ? and status = 'Delivered'
        '''
        arguments = [user_id]

        return db.execute(sql, arguments).fetchall()

    @staticmethod
    def create_order(data, user_id):
        db = get_db()

        # Get restaurant_id from the first meal
        if 'items' not in data or not data['items']:
            abort(400, "Order must contain items")

        meal_sql = '''
            SELECT restaurant
            FROM meal
            WHERE id = ?
        '''
        restaurant_id = db.execute(meal_sql, [data['items'][0]['meal_id']]).fetchone()['restaurant']

        sql = '''
            INSERT INTO orders (
                total_price, 
                status, 
                payment_method, 
                delivery_address, 
                created_at, 
                user,
                restaurant_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        '''
        arguments = [
            data['total_price'],
            'Waiting for pickup',
            data['payment_method'],
            data['delivery_address'],
            datetime.today().strftime('%Y-%m-%d'),
            user_id,
            restaurant_id
        ]

        db.execute(sql, arguments)
        db.commit()

        order_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

        # Create order items
        if 'items' in data:
            for item in data['items']:
                sql = '''
                    INSERT INTO order_items (quantity, unit_price, meal, order_id)
                    VALUES (?, ?, ?, ?)
                '''
                item_args = [item['quantity'], item['unit_price'], item['meal_id'], order_id]
                db.execute(sql, item_args)

            db.commit()

    @staticmethod
    def get_all_waiting_orders():
        db = get_db()

        sql = '''
            SELECT id, total_price, status, payment_method, delivery_address, created_at
            FROM orders WHERE status = 'Waiting for pickup'
        '''

        return db.execute(sql).fetchall()

    @staticmethod
    def get_all_accepted_orders(courier_id):
        db = get_db()

        sql = '''
            SELECT id, total_price, status, payment_method, delivery_address, created_at
            FROM orders WHERE status = 'On the way' AND courier = ?
        '''
        arguments = [courier_id]

        return db.execute(sql, arguments).fetchall()

    @staticmethod
    def get_all_delivered_orders(courier_id):
        db = get_db()

        sql = '''
            SELECT 
                o.id,
                o.total_price,
                o.status,
                o.payment_method,
                o.delivery_address,
                o.created_at,
                ds.pickup_time,
                ds.delivery_time,
                ds.distance,
                ROUND(
                    (JULIANDAY(ds.delivery_time) - JULIANDAY(ds.pickup_time)) * 24 * 60
                ) as delivery_duration_minutes
            FROM orders o
            JOIN delivery_stats ds ON o.delivery_stat = ds.id
            WHERE o.status = 'Delivered' 
            AND o.courier = ?
        '''
        arguments = [courier_id]

        return db.execute(sql, arguments).fetchall()

    @staticmethod
    def accept_order(order_id, courier_id):
        db = get_db()

        sql = '''
            INSERT INTO delivery_stats (pickup_time, delivery_time, distance)
            VALUES (datetime('now', 'localtime'), NULL, NULL)
        '''
        db.execute(sql)
        stats_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

        sql = '''
            UPDATE orders 
            SET status = 'On the way',
                courier = ?,
                delivery_stat = ?
            WHERE id = ?
        '''
        arguments = [courier_id, stats_id, order_id]

        db.execute(sql, arguments)
        db.commit()

    @staticmethod
    def deliver_order(order_id):
        db = get_db()

        import random
        distance = round(random.uniform(1, 11), 2)

        sql = '''
            UPDATE delivery_stats 
            SET delivery_time = datetime('now', 'localtime'),
                distance = ?
            WHERE id = (
                SELECT delivery_stat 
                FROM orders 
                WHERE id = ?
            )
        '''
        db.execute(sql, [distance, order_id])

        sql = '''
            UPDATE orders SET status = 'Delivered' WHERE id = ?
        '''
        db.execute(sql, [order_id])
        db.commit()

    @staticmethod
    def get_order_details(order_id):
        db = get_db()

        sql = '''
            SELECT 
                o.id as order_id,
                o.total_price,
                o.status,
                o.payment_method,
                o.delivery_address,
                o.created_at,
                oi.quantity,
                oi.unit_price,
                m.name as meal_name,
                m.description as meal_description,
                r.name as restaurant_name
            FROM orders o
            JOIN order_items oi ON o.id = oi.order_id
            JOIN meal m ON oi.meal = m.id
            JOIN restaurant r ON m.restaurant = r.id
            WHERE o.id = ?
        '''
        arguments = [order_id]

        return db.execute(sql, arguments).fetchall()

    @staticmethod
    def get_delivery_stats(order_id):
        db = get_db()

        sql = '''
            SELECT 
                ds.*,
                ROUND(
                    (JULIANDAY(delivery_time) - JULIANDAY(pickup_time)) * 24 * 60
                ) as delivery_duration_minutes
            FROM delivery_stats ds
            JOIN orders o ON o.delivery_stat = ds.id
            WHERE o.id = ?
        '''

        return db.execute(sql, [order_id]).fetchone()