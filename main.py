from flask import Flask, jsonify, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
from errors import NotFoundCafe
import random


API_KEY = "TopSecretAPIKey"

app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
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

    def to_dict(self):
        # Method 1.
        dictionary = {}
        # Loop through each column in the data record
        for column in self.__table__.columns:
            # Create a new dictionary entry;
            # where the key is the name of the column
            # and the value is the value of the column
            dictionary[column.name] = getattr(self, column.name)
        return dictionary

        # # Method 2. Alternatively use Dictionary Comprehension to do the same thing.
        # return {column.name: getattr(self, column.name) for column in self.__table__.columns}


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


# HTTP GET - Read Record
@app.route("/random")
def random_cafe():
    # random_id = randint(0, len(db.session.execute(db.select(Cafe)).scalars().all()))
    # cafe_chosen = db.get_or_404(Cafe, random_id)
    # print(cafe_chosen)

    all_cafes = db.session.execute(db.select(Cafe)).scalars().all()
    random_cafe = random.choice(all_cafes)

    # Turn our random_cafe SQLAlchemy Object into a JSON. This process is called serialization.
    # return jsonify(cafe={
    #     "id": random_cafe.id,
    #     "name": random_cafe.name,
    #     "map_url": random_cafe.map_url,
    #     "img_url": random_cafe.img_url,
    #     "location": random_cafe.location,
    #     "seats": random_cafe.seats,
    #     "has_toilet": random_cafe.has_toilet,
    #     "has_wifi": random_cafe.has_wifi,
    #     "has_sockets": random_cafe.has_sockets,
    #     "can_take_calls": random_cafe.can_take_calls,
    #     "coffee_price": random_cafe.coffee_price,
    # })
    return jsonify(cafe=random_cafe.to_dict())


@app.route("/all")
def all_cafes():
    cafes_list = db.session.execute(db.select(Cafe)).scalars().all()
    return jsonify(cafes = [cafe.to_dict() for cafe in cafes_list])

@app.route("/search")
def search_cafe():
    location = request.args.get("loc")
    cafes_list = db.session.execute(db.select(Cafe).where(Cafe.location==location)).scalars().all()
    if not cafes_list:
        return jsonify(error= NotFoundCafe().dict()), 404
    elif len(cafes_list) == 1:
        return jsonify(cafe=cafes_list[0].to_dict())
    else:
        return jsonify(cafes = [cafe.to_dict() for cafe in cafes_list])

# HTTP POST - Create Record

@app.route("/add", methods=["POST", "GET"])
def add_cafe():

    name = request.form.get("name")
    map_url = request.form.get("map_url")
    img_url = request.form.get("img_url")
    location = request.form.get("location")
    seats = request.form.get("seats")
    has_toilet = True if request.form.get("has_toilet").lower() == 'true' else False
    has_wifi = True if request.form.get("has_wifi").lower() == 'true' else False
    has_sockets = True if request.form.get("has_sockets").lower() == 'true' else False
    can_take_calls = True if request.form.get("can_take_calls").lower() == 'true' else False
    coffee_price = request.form.get("coffee_price")

    db.session.add(Cafe(name=name,
                        map_url=map_url,
                        img_url=img_url,
                        location=location,
                        seats=seats,
                        has_toilet=has_toilet,
                        has_wifi=has_wifi,
                        has_sockets=has_sockets,
                        can_take_calls=can_take_calls))

    db.session.commit()
    return jsonify(response={"success":"Successfully added the new cafe."}), 200

# HTTP PUT/PATCH - Update Record
@app.route("/update-price/<int:cafe_id>", methods=["GET", "PATCH"])
def update_price(cafe_id):
    new_price = request.args.get("new_price")
    try:
        cafe = db.session.execute(db.select(Cafe).where(Cafe.id == cafe_id)).scalar()
    except AttributeError:
        return jsonify(error={"Not Found":"Sorry a cafe with that id was not found in the database."}), 404
    else:
        print(cafe.coffee_price, new_price)
        cafe.coffee_price = new_price
        db.session.commit()
        return jsonify({"success":"Successfully updated the price."}), 200


# HTTP DELETE - Delete Record
@app.route("/report-closed/<int:cafe_id>", methods=["DELETE"])
def delete_cafe(cafe_id):
    if request.args.get("api-key") == API_KEY:
        cafe_to_delete = db.session.get(entity=Cafe, ident=cafe_id)  # Returns None if cafe_id is not found
        if cafe_to_delete is None:
            return jsonify(error={"Not Found":"Sorry a cafe with that id was not found in the database."}), 404
        else:
            db.session.delete(cafe_to_delete)
            db.session.commit()
            return jsonify({"success":"Successfully deleted the cafe."}), 200
    else:
        return jsonify({"error":"Sorry, that's not allowed. Make sure you have the correct api_key."}), 403

if __name__ == '__main__':
    app.run(debug=True)
