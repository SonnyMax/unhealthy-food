from flask import Blueprint, request, flash, session, redirect, url_for, render_template

import auth
import forms
from service.user_service import UserService

user_bp = Blueprint('user', __name__)

@user_bp.route('/signin', methods=['GET', 'POST'])
def sign_in():
    form = forms.SignInForm(request.form)

    if request.method == 'POST':
        user = UserService.verify(request.form['login'], request.form['password'])
        if not user:
            flash('😣 Incorrect username or password!', 'error')
        else:
            session['authenticated'] = 1
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_role'] = user['name']
            session['cart'] = []
            session['cart_count'] = 0
            return redirect(url_for('dashboard.page'))

    return render_template("auth/sign_in/page.jinja", form=form)


@user_bp.route('/signout')
def signout():
    session.clear()
    return redirect(url_for('user.sign_in'))


@user_bp.route('/profile')
@auth.login_required
def profile():
    user = UserService.get_user_by_id(session['user_id'])

    return render_template("auth/profile/page.jinja", user=user)


@user_bp.route('/signup', methods=['GET', 'POST'])
def sign_up():
    form = forms.SignUpForm(request.form)

    if request.method == 'POST':
        UserService.create_user(request.form)
        flash('🎉 Account created successfully', 'success')
        return redirect(url_for('user.sign_in'))

    return render_template("auth/sign_up/page.jinja", form=form)


@user_bp.route('/edit', methods=['GET', 'POST'])
@auth.login_required
def edit_profile():
    user = UserService.get_user_by_id(session['user_id'])
    form = forms.SignUpForm(data=user)

    if request.method == 'POST':
        UserService.edit_user(request.form, session['user_id'])
        flash('🎉 Profile updated successfully', 'success')
        return redirect(url_for('user.profile'))

    return render_template("auth/profile/edit/page.jinja",
                           form=form)


@user_bp.route('/change_password', methods=['GET', 'POST'])
@auth.login_required
def change_password():
    user = UserService.get_user_by_id(session['user_id'])
    form = forms.ChangePasswordForm(data=user)

    if request.method == 'POST':
        if UserService.change_password(request.form, session['user_id']):
            flash('🎉 Password updated successfully', 'success')
            return redirect(url_for('user.profile'))
        else:
            flash('😣 Incorrect password', 'error')

    return render_template("auth/profile/change_password/page.jinja", form=form)


@user_bp.route('/become_courier', methods=['GET', 'POST'])
@auth.login_required
def become_courier():
    user = UserService.get_user_by_id(session['user_id'])

    if session['user_role'] == "courier":
        flash('😅 You are already a courier', 'info')
        return redirect(url_for('user.profile'))

    if request.method == 'POST':
        if 'become_courier_button' in request.form:
            UserService.become_courier(session['user_id'])
            flash('🎉 You have successfully applied to become a courier', 'success')
        return redirect(url_for('user.profile'))

    return render_template("auth/profile/become_courier/page.jinja", user=user)


@user_bp.route('/become_restaurant', methods=['GET', 'POST'])
@auth.login_required
def become_restaurant():
    user = UserService.get_user_by_id(session['user_id'])
    form = forms.NewRestaurantForm()

    if session['user_role'] == "restaurant":
        flash('😅 You are already a restaurant owner', 'info')
        return redirect(url_for('user.profile'))

    if request.method == 'POST':
        if 'become_restaurant_button' in request.form:
            UserService.become_restaurant(request.form)
            flash('🎉 You have successfully applied to become a restaurant owner', 'success')
        return redirect(url_for('user.profile'))

    return render_template("auth/profile/become_restaurant/page.jinja",
                           user=user,
                           form=form)