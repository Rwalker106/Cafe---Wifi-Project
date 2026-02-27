from flask import Flask, render_template, redirect, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
from flask_wtf import FlaskForm
from wtforms.validators import DataRequired, URL
from wtforms import BooleanField, StringField, SubmitField, URLField
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['DEBUG'] = os.getenv('DEBUG')
Bootstrap5(app)


class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db= SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)
    

class CafeForm(FlaskForm):
    name = StringField('Cafe name', validators=[DataRequired(message='Cafe name is required')])
    map_url = URLField('Map URL', validators=[DataRequired(message='This field is requires a URL.'), URL(require_tld=True, message='Please enter a valid URL.')])
    img_url = URLField('Image', validators=[DataRequired(message='This field is required.')])
    location = StringField('Location', validators=[DataRequired(message='This field is required')])
    seats = StringField('Seats Available', validators=[DataRequired(message="This field is required")])
    has_toilet = BooleanField('Has Restrooms')
    has_wifi = BooleanField('Has Wifi')
    has_sockets = BooleanField('Has Power Sockets')
    can_take_calls = BooleanField('Can Take Calls')
    coffee_price = StringField('Coffee Price', validators=[DataRequired(message='This field is required.')])
    submit = SubmitField('Submit')


with app.app_context():
    db.create_all()

def to_dict(obj):
    return {
        'id': obj.id,
        'name': obj.name,
        'map_url': obj.map_url,
        'img_url': obj.img_url,
        'location': obj.location,
        'seats': obj.seats,
        'has_toilet':obj.has_toilet,
        'has_wifi':obj.has_wifi,
        'has_sockets':obj.has_sockets,
        'can_take_calls':obj.can_take_calls,
        'coffee_price': obj.coffee_price
        }
    

@app.route("/")
def home():
    # Getting all cafes by default
    result = db.session.execute(db.select(Cafe).order_by(Cafe.id))
    all_cafes = result.scalars().all()
    return render_template('index.html',cafes=all_cafes)


@app.route("/add", methods=['GET', 'POST'])
def add_cafe():
    """Adding a new cafe to the database"""
    form = CafeForm()
    if form.validate_on_submit():
        new_cafe = Cafe(
            name=form.name.data,
            map_url=form.map_url.data,
            img_url=form.img_url.data,
            location=form.location.data,
            seats=form.seats.data,
            has_toilet=form.has_toilet.data,
            has_wifi=form.has_wifi.data,
            has_sockets=form.has_sockets.data,
            can_take_calls=form.can_take_calls.data,
            coffee_price=form.coffee_price.data
        )
        db.session.add(new_cafe)
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('add.html', form=form)


@app.route("/cafe/<int:id>")
def cafe_detail(id):
    """Shows the selected cafe"""
    cafe = db.get_or_404(Cafe, id)
    return render_template('cafe.html', cafe=cafe)

@app.route('/remove/<int:id>', methods=['GET','POST'])
def remove_cafe(id):
    """Removes a cafe from the list"""
    cafe_to_remove = db.get_or_404(Cafe, id)
    db.session.delete(cafe_to_remove)
    db.session.commit()
    return redirect(url_for('home'))
    


if __name__ == '__main__':
    app.run(debug='DEBUG')