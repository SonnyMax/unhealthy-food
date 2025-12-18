from flask import Blueprint, render_template, redirect, url_for, session, flash
from functools import wraps
from service.admin_service import AdminService

admin_view_bp = Blueprint('admin_view', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('authenticated'):
            return redirect(url_for('user.sign_in'))
        if session.get('user_role') != 'admin':
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('dashboard.page'))
        return f(*args, **kwargs)

    return decorated_function


@admin_view_bp.route("/")
@admin_required
def page():
    statistics = AdminService.get_statistics()
    delivery_stats = AdminService.get_delivery_stats()

    pending_restaurants = AdminService.get_pending_restaurants()
    pending_couriers = AdminService.get_pending_couriers()

    statistics.update(delivery_stats)
    return render_template("admin_view/page.jinja",
                           pending_restaurants=pending_restaurants,
                           pending_couriers=pending_couriers,
                           active_tab='statistics',
                           **statistics)


@admin_view_bp.route("/approve_restaurant/<int:id>", methods=['POST'])
@admin_required
def approve_restaurant(id):
    AdminService.approve_restaurant(id)
    flash('Restaurant approved successfully', 'success')
    return redirect(url_for('admin_view.page'))


@admin_view_bp.route("/reject_restaurant/<int:id>", methods=['POST'])
@admin_required
def reject_restaurant(id):
    AdminService.reject_restaurant(id)
    flash('Restaurant rejected', 'success')
    return redirect(url_for('admin_view.page'))


@admin_view_bp.route("/approve_courier/<int:id>", methods=['POST'])
@admin_required
def approve_courier(id):
    AdminService.approve_courier(id)
    flash('Courier approved successfully', 'success')
    return redirect(url_for('admin_view.page'))


@admin_view_bp.route("/reject_courier/<int:id>", methods=['POST'])
@admin_required
def reject_courier(id):
    AdminService.reject_courier(id)
    flash('Courier rejected', 'success')
    return redirect(url_for('admin_view.page'))
