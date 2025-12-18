from database.database import get_db


class AdminService:
    @staticmethod
    def get_statistics():
        db = get_db()

        # Get total orders count and revenue with courier and restaurant payments
        orders_sql = '''
            WITH OrderTotals AS (
                SELECT 
                    o.id,
                    o.total_price,
                    d.distance,
                    r.commission_rate,
                    o.total_price * (r.commission_rate) as platform_commission,
                    o.total_price * (1 - r.commission_rate) as restaurant_payment
                FROM orders o
                LEFT JOIN delivery_stats d ON o.delivery_stat = d.id
                LEFT JOIN restaurant r ON o.restaurant_id = r.id
            )
            SELECT 
                COUNT(*) as total_orders,
                COALESCE(SUM(total_price), 0) as gross_revenue,
                COALESCE(SUM(distance * 2), 0) as courier_payments,
                COALESCE(SUM(restaurant_payment), 0) as restaurant_payments,
                COALESCE(SUM(platform_commission), 0) as platform_commission,
                COALESCE(SUM(total_price), 0) - 
                COALESCE(SUM(distance * 2), 0) - 
                COALESCE(SUM(restaurant_payment), 0) as net_revenue
            FROM OrderTotals
        '''
        orders_stats = db.execute(orders_sql).fetchone()

        restaurants_sql = '''
            SELECT COUNT(*) as active_restaurants
            FROM restaurant
            WHERE is_approved = 1
        '''
        restaurants_stats = db.execute(restaurants_sql).fetchone()

        couriers_sql = '''
            SELECT COUNT(*) as active_couriers
            FROM users
            WHERE user_role = 4
        '''
        couriers_stats = db.execute(couriers_sql).fetchone()

        return {
            'total_orders': orders_stats['total_orders'],
            'gross_revenue': orders_stats['gross_revenue'],
            'courier_payments': orders_stats['courier_payments'],
            'restaurant_payments': orders_stats['restaurant_payments'],
            'platform_commission': orders_stats['platform_commission'],
            'net_revenue': orders_stats['net_revenue'],
            'active_restaurants': restaurants_stats['active_restaurants'],
            'active_couriers': couriers_stats['active_couriers']
        }

    @staticmethod
    def get_delivery_stats():
        db = get_db()

        sql = '''
            SELECT 
                AVG(
                    ROUND(
                        (JULIANDAY(delivery_time) - JULIANDAY(pickup_time)) * 24 * 60
                    )
                ) as avg_delivery_time,
                AVG(distance) as avg_distance
            FROM delivery_stats
        '''

        stats = db.execute(sql).fetchone()
        return {
            'average_delivery_time': round(stats['avg_delivery_time'] if stats['avg_delivery_time'] else 0, 2),
            'average_distance': round(stats['avg_distance'] if stats['avg_distance'] else 0, 2)
        }

    @staticmethod
    def get_pending_restaurants():
        db = get_db()

        sql = '''
            SELECT r.*, u.username as owner_name, u.email as owner_email
            FROM restaurant r
            JOIN users u ON r.owner_id = u.id
            WHERE r.is_approved = 0
        '''

        return db.execute(sql).fetchall()

    @staticmethod
    def get_pending_couriers():
        db = get_db()

        sql = '''
            SELECT id, username, email, phone, address
            FROM users
            WHERE user_role = 2 AND wannabe_courier = 1
        '''

        return db.execute(sql).fetchall()

    @staticmethod
    def approve_restaurant(restaurant_id):
        db = get_db()
        db.execute('UPDATE restaurant SET is_approved = 1 WHERE id = ?', [restaurant_id])
        db.commit()

    @staticmethod
    def reject_restaurant(restaurant_id):
        db = get_db()
        db.execute('DELETE FROM restaurant WHERE id = ?', [restaurant_id])
        db.commit()

    @staticmethod
    def approve_courier(courier_id):
        db = get_db()
        db.execute('UPDATE users SET wannabe_courier = 0, user_role = 4 WHERE id = ? AND user_role = 2', [courier_id])
        db.commit()

    @staticmethod
    def reject_courier(courier_id):
        db = get_db()
        db.execute('UPDATE users SET wannabe_courier = 0 WHERE id = ? AND user_role = 2', [courier_id])
        db.commit()
