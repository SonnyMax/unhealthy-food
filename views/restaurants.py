# views/restaurants.py
from io import BytesIO

from flask import Blueprint, render_template, request, flash, redirect, url_for, session, send_file

import forms
from service.image_service import ImageService
from service.restaurant_service import RestaurantService
from service.meal_service import MealService

restaurants_bp = Blueprint('restaurants', __name__)


@restaurants_bp.route('', methods=['GET'])
def page():
    # Get all restaurants
    restaurants = RestaurantService.get_all()
    # current_restaurant = restaurants[0] if restaurants else None
    restaurant = RestaurantService.get_by_owner_id()


    # Get meals for the first restaurant if it exists
    # meals = MealService.get_all(current_restaurant['id']) if current_restaurant else []
    meals = MealService.get_all(restaurant['id']) if restaurant else []


    def get_meals(restaurant_id):
        return MealService.get_all(restaurant_id)

    return render_template(
        "restaurants/page.jinja",
        restaurants=restaurants if restaurants else [],
        # current_restaurant=current_restaurant,
        meals=meals,
        get_meals=get_meals,
        restaurant=restaurant
    )


@restaurants_bp.route('/<restaurant_id>/meals/new', methods=['GET', 'POST'])
def add_meal(restaurant_id):
    form = forms.NewMealForm(request.form)

    if request.method == 'POST':
        MealService.create_meal(
            restaurant_id=restaurant_id,
            name=request.form['name'],
            description=request.form['description'],
            price=float(request.form['price']),
            is_available=int(request.form.get('is_available', 1)),
            is_special=int(request.form.get('is_special', 1)),
            valid_from=request.form['valid_from'],
            valid_to=request.form['valid_to'],
            image=request.files['image']
        )
        flash('✅ Meal was added successfully.', 'success')
        return redirect(url_for('restaurants.page'))

    return render_template(
        "restaurants/meals/new/page.jinja",
        restaurant_id=restaurant_id,
        form=form
    )


@restaurants_bp.route('/<restaurant_id>/meals/<meal_id>', methods=['GET', 'POST'])
def edit_meal(restaurant_id, meal_id):
    from datetime import datetime

    meal = MealService.get_by_id(meal_id)
    meal = dict(meal)
    meal['valid_from'] = datetime.strptime(meal['valid_from'], '%Y-%m-%d').date()
    meal['valid_to'] = datetime.strptime(meal['valid_to'], '%Y-%m-%d').date()

    form = forms.NewMealForm(request.form, data=meal)

    if request.method == 'POST':
        MealService.update_meal(
            meal_id=meal_id,
            name=request.form['name'],
            description=request.form['description'],
            price=float(request.form['price']),
            is_available=int(request.form.get('is_available', 1)),
            is_special=int(request.form.get('is_special', 1)),
            valid_from=form.valid_from.data.strftime('%Y-%m-%d'),
            valid_to=form.valid_to.data.strftime('%Y-%m-%d'),
            image=request.files['image']
        )
        flash('✅ Meal was updated successfully.', 'success')
        return redirect(url_for('restaurants.page'))

    return render_template(
        "restaurants/meals/edit/page.jinja",
        meal=meal,
        form=form
    )


@restaurants_bp.route('/<restaurant_id>/meals/<meal_id>/delete', methods=['GET', 'POST'])
def delete_meal(restaurant_id, meal_id):
    meal = MealService.get_by_id(meal_id)

    if request.method == 'POST':
        if 'delete_button' in request.form:
            MealService.delete_meal(meal_id)
            flash('✅ Meal was deleted successfully.', 'success')
        return redirect(url_for('restaurants.page'))

    return render_template(
        "restaurants/meals/delete/page.jinja",
        meal=meal
    )


@restaurants_bp.route('/<restaurant_id>/meals/<meal_id>/toggle', methods=['POST'])
def toggle_meal_availability(restaurant_id, meal_id):
    meal = MealService.get_by_id(meal_id)

    if meal:
        new_status = 0 if meal['is_available'] == 1 else 1
        MealService.update_meal_availability(meal_id, new_status)
        status_text = "available" if new_status == 1 else "unavailable"
        flash(f'✅ Meal is now {status_text}.', 'success')
    else:
        flash('❌ Meal not found.', 'error')

    return redirect(url_for('restaurants.page'))

@restaurants_bp.route('/image/<int:image_id>')
def get_image(image_id):
    image = ImageService.get_image_by_id(image_id)
    if image:
        return send_file(
            BytesIO(image['data']),
            mimetype=image['mimetype'],
            download_name=image['name']
        )
    return 'Image not found', 404
