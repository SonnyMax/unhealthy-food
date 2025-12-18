from flask import Flask

from database import database
from views.admin_view import admin_view_bp
from views.cart import cart_bp
from views.dashboard import dashboard_bp
from views.orders import orders_bp
from views.restaurants import restaurants_bp
from views.user import user_bp

app = Flask(__name__)
app.config['DEBUG'] = True
app.config.from_object('config')
database.init_app(app)

app.register_blueprint(dashboard_bp, url_prefix='/')
app.register_blueprint(restaurants_bp, url_prefix='/restaurants')
app.register_blueprint(orders_bp, url_prefix='/orders')
app.register_blueprint(user_bp, url_prefix='/user')
app.register_blueprint(cart_bp, url_prefix='/cart')
app.register_blueprint(admin_view_bp, url_prefix='/admin')
if __name__ == '__main__':
    app.run('0.0.0.0', port=5001, debug=True)
