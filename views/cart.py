from flask import Blueprint, render_template, session, flash, redirect, url_for
from service.meal_service import MealService
import auth

cart_bp = Blueprint('cart', __name__)


@cart_bp.route("/")
@auth.login_required
def page():
   cart_items = []
   total = 0
   grouped_items = {}

   if 'cart' in session and session['cart']:
       for item in session['cart']:
           meal_id = item['meal_id']
           if meal_id not in grouped_items:
               meal = MealService.get_by_id(meal_id)
               grouped_items[meal_id] = {
                   'meal': meal,
                   'quantity': 0,
                   'subtotal': 0
               }
           grouped_items[meal_id]['quantity'] += 1
           grouped_items[meal_id]['subtotal'] = float(grouped_items[meal_id]['meal']['price']) * grouped_items[meal_id]['quantity']
           total += float(grouped_items[meal_id]['meal']['price'])

       cart_items = list(grouped_items.values())
       session['cart_count'] = len(session['cart'])
       session.modified = True

   return render_template("cart/page.jinja",
                        cart_items=cart_items,
                        total=total)

@cart_bp.route("/remove/<meal_id>", methods=['POST'])
@auth.login_required
def remove_item(meal_id):
    if 'cart' in session:
        session['cart'] = [item for item in session['cart'] if item['meal_id'] != meal_id]
        session['cart_count'] = len(session['cart'])
        session.modified = True
        flash('✅ Item removed from cart', 'success')
    return redirect(url_for('cart.page'))