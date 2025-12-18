from flask import Blueprint, render_template

from service.meal_service import MealService

# TODO SOLVE GENERATION OF SPECIAL ORDERS FOR OUR APP
dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route("/")
def page():
    meals = MealService.get_all_special()

    return render_template("dashboard/page.jinja",
                           meals=meals)