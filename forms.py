from random import choices

from flask_wtf import FlaskForm
from wtforms import validators
from wtforms.fields.choices import SelectField
from wtforms.fields.datetime import DateField
from wtforms.fields.numeric import DecimalField
from wtforms.fields.simple import StringField, PasswordField, FileField
from wtforms.form import Form


class SignInForm(Form):
    login = StringField(name='login', label='Username', validators=[validators.Length(min=2, max=30), validators.InputRequired()])
    password = PasswordField(name='password', label='Password', validators=[validators.Length(min=3), validators.InputRequired()])


class SignUpForm(Form):
    username = StringField(name='username', label='Username', validators=[validators.Length(min=2, max=30), validators.InputRequired()])
    email = StringField(name='email', label='Email', validators=[validators.Email(), validators.InputRequired()])
    phone = StringField(name='phone', label='Phone', validators=[validators.Length(min=9, max=13), validators.InputRequired()])
    address = StringField(name='address', label='Address', validators=[validators.Length(min=5, max=50), validators.InputRequired()])
    password = PasswordField(name='password', label='Password', validators=[validators.Length(min=3), validators.InputRequired()])


class ChangePasswordForm(Form):
    old_password = PasswordField(name='old_password', label='Old Password', validators=[validators.Length(min=3), validators.InputRequired()])
    new_password = PasswordField(name='new_password', label='New Password', validators=[validators.Length(min=3), validators.InputRequired()])


class NewMealForm(FlaskForm):
    name = StringField(name='name', label='Name', validators=[validators.Length(min=2, max=30), validators.InputRequired()])
    description = StringField(name='description', label='Description', validators=[validators.Length(min=2, max=200), validators.InputRequired()])
    price = DecimalField(name='price', label='Price', validators=[validators.NumberRange(min=0.1), validators.InputRequired()])
    is_available = SelectField(name='is_available', label='Is Available', choices=[(0, 'No'), (1, 'Yes')], validators=[validators.InputRequired()])
    is_special = SelectField(name='is_special', label='Is Special', choices=[(0, 'No'), (1, 'Yes')], validators=[validators.InputRequired()])
    valid_from = DateField(name='valid_from', label='Valid From', validators=[validators.InputRequired()])
    valid_to = DateField(name='valid_to', label='Valid To', validators=[validators.InputRequired()])
    image = FileField(name='image', label='Image', validators=[validators.DataRequired()])


class OrderForm(Form):
    def __init__(self, data, payment_methods):
        super(OrderForm, self).__init__(data)
        self.payment_method.choices = [(item['name'], item['name']) for item in payment_methods]

    total_price = DecimalField(name='total_price', label='Total Price', validators=[validators.NumberRange(min=0.1), validators.InputRequired()])
    payment_method = SelectField(name='payment_method', label='Payment Method', choices=[], validators=[validators.InputRequired()])
    delivery_address = StringField(name='delivery_address', label='Delivery Address', validators=[validators.Length(min=5, max=50), validators.InputRequired()])


class NewRestaurantForm(Form):
    name = StringField(name='name', label='Name', validators=[validators.Length(min=2, max=30), validators.InputRequired()])
    description = StringField(name='description', label='Description', validators=[validators.Length(min=2, max=200), validators.InputRequired()])
    address = StringField(name='address', label='Address', validators=[validators.Length(min=5, max=50), validators.InputRequired()])
    phone = StringField(name='phone', label='Phone', validators=[validators.Length(min=9, max=13), validators.InputRequired()])
    commission_rate = DecimalField(name='commission_rate', label='Commission', validators=[validators.NumberRange(min=0, max=1), validators.InputRequired()])