from flask import Blueprint, render_template, session, request, redirect, url_for, flash, abort
import auth
from service.order_service import OrderService
from service.meal_service import MealService

orders_bp = Blueprint('orders', __name__)


@orders_bp.route("/")
@auth.login_required
def page():
    """Main orders page showing different order statuses"""
    current_orders = OrderService.get_all_user_current_orders(session['user_id'])
    historical_orders = OrderService.get_all_user_historical_orders(session['user_id'])
    waiting_orders = OrderService.get_all_waiting_orders()
    accepted_orders = OrderService.get_all_accepted_orders(session['user_id'])
    delivered_orders = OrderService.get_all_delivered_orders(session['user_id'])

    return render_template("orders/page.jinja",
                           current_orders=current_orders,
                           historical_orders=historical_orders,
                           waiting_orders=waiting_orders,
                           accepted_orders=accepted_orders,
                           delivered_orders=delivered_orders)


@orders_bp.route('/checkout', methods=['GET', 'POST'])
@auth.login_required
def checkout():
    cart_items = []
    total = 0

    if 'cart' not in session or not session['cart']:
        flash('❌ Your cart is empty', 'error')
        return redirect(url_for('cart.page'))

    for item in session['cart']:
        meal = MealService.get_by_id(item['meal_id'])
        cart_items.append({
            'meal': meal,
            'quantity': item.get('quantity', 1),
            'subtotal': float(meal['price']) * item.get('quantity', 1)
        })
        total += float(meal['price']) * item.get('quantity', 1)

    if request.method == 'POST':
        street = request.form.get('street')
        house_number = request.form.get('house_number')
        apartment_number = request.form.get('apartment_number')
        city = request.form.get('city')
        postal_code = request.form.get('postal_code')
        delivery_instructions = request.form.get('delivery_instructions')
        payment_method = request.form.get('payment_method')

        if not all([street, house_number, city, postal_code, payment_method]):
            flash('❌ Please fill in all required fields', 'error')
            return redirect(url_for('orders.checkout'))

        # Formátování adresy pro uložení do databáze
        delivery_address_parts = [
            f"{street} {house_number}",
            f"Apt {apartment_number}" if apartment_number else None,
            city,
            postal_code,
            f"Instructions: {delivery_instructions}" if delivery_instructions else None
        ]
        # Spojí části adresy a odfiltruje prázdné hodnoty
        formatted_address = "\n".join(filter(None, delivery_address_parts))

        # V checkout route, kde vytváříme objednávku:
        order_data = {
            'total_price': total,
            'payment_method': payment_method,
            'delivery_address': formatted_address,
            'items': [{
                'quantity': item['quantity'],
                'unit_price': item['meal']['price'],
                'meal_id': item['meal']['id']
            } for item in cart_items]
        }

        try:
            OrderService.create_order(order_data, session['user_id'])
            # ...
            # Vyčištění košíku
            session.pop('cart', None)
            session.pop('cart_count', None)
            flash('✅ Order placed successfully!', 'success')
            return redirect(url_for('restaurants.page'))
        except Exception as e:
            flash('❌ Error creating order', 'error')
            return redirect(url_for('orders.checkout'))

    return render_template('checkout/page.jinja',
                           cart_items=cart_items,
                           total=total)


@orders_bp.route("/add-to-cart", methods=['POST'])
@auth.login_required
def add_to_cart():
    """Add item to shopping cart"""
    meal_id = request.form.get('meal_id')
    restaurant_id = request.form.get('restaurant_id')

    if 'cart' not in session:
        session['cart'] = []
        session['cart_count'] = 0

    cart_item = {
        'meal_id': meal_id,
        'restaurant_id': restaurant_id,
        'quantity': 1
    }

    session['cart'].append(cart_item)
    session['cart_count'] = len(session['cart'])
    session.modified = True

    flash('✅ Added to cart', 'success')
    if request.referrer and 'restaurants' in request.referrer:
        return redirect(url_for('restaurants.page'))
    return redirect(request.referrer)


@orders_bp.route("/accept_order/<int:order_id>", methods=['GET', 'POST'])
@auth.login_required
def accept_order(order_id):
    """Accept order by courier"""
    OrderService.accept_order(order_id, session['user_id'])
    flash('✅ Order accepted', 'success')
    return redirect(url_for('orders.page'))


@orders_bp.route("/deliver_order/<int:order_id>", methods=['GET', 'POST'])
@auth.login_required
def deliver_order(order_id):
    """Mark order as delivered"""
    OrderService.deliver_order(order_id)
    flash('✅ Order delivered', 'success')
    return redirect(url_for('orders.page'))


@orders_bp.route('/detail/<int:order_id>')
@auth.login_required
def detail(order_id):
    order_details = OrderService.get_order_details(order_id)
    if not order_details:
        abort(404)

    delivery_stats = OrderService.get_delivery_stats(order_id)

    return render_template('orders/detail.jinja',
                           order_details=order_details,
                           delivery_stats=delivery_stats)
