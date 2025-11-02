# ---------------------------------------------
# MiniShop - Panel de Administración
# Flask + SQLAlchemy + Tailwind
# ---------------------------------------------

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from datetime import datetime
import os
from models import db

# Inicialización de la app Flask
app = Flask(__name__)
app.secret_key = "minishop_secret_key"

# Configuración de la base de datos (SQLite)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///minishop.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Configuración de carpeta para imágenes
UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Inicializar base de datos
db = SQLAlchemy(app)


# ------------------------
# MODELOS
# ------------------------

class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    products = db.relationship("Product", backref="category", lazy=True)


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(200))
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Crear las tablas si no existen
with app.app_context():
    db.create_all()


# ------------------------
# RUTAS PÚBLICAS
# ------------------------

@app.route("/")
def base():
    category = request.args.get("category")
    query = Product.query
    if category:
        query = query.join(Category).filter(Category.name == category)
    products = query.all()
    categories = Category.query.all()
    return render_template("base.html", products=products, categories=categories)


@app.route("/product/<int:id>")
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template("product_detail.html", product=product)


# ------------------------
# PANEL DE ADMINISTRACIÓN
# ------------------------

@app.route("/admin")
def admin_dashboard():
    products = Product.query.all()
    categories = Category.query.all()
    return render_template("admin/dashboard.html", products=products, categories=categories)


@app.route("/admin/product/new", methods=["GET", "POST"])
def create_product():
    categories = Category.query.all()
    if request.method == "POST":
        name = request.form["name"]
        desc = request.form["description"]
        price = float(request.form["price"])
        category_id = request.form["category"]
        image = request.files["image"]

        filename = None
        if image and image.filename:
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))


        new_product = Product(
            name=name,
            description=desc,
            price=price,
            category_id=category_id,
            image=f"/static/uploads/{filename}" if filename else None,
        )

        db.session.add(new_product)
        db.session.commit()
        flash("✅ Producto creado exitosamente", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin/create_product.html", categories=categories)


@app.route("/admin/product/<int:id>/edit", methods=["GET", "POST"])
def edit_product(id):
    product = Product.query.get_or_404(id)
    categories = Category.query.all()

    if request.method == "POST":
        product.name = request.form["name"]
        product.description = request.form["description"]
        product.price = float(request.form["price"])
        product.category_id = request.form["category"]

        image = request.files["image"]
        if image and image.filename:
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            product.image = f"/static/uploads/{filename}"

        db.session.commit()
        flash("✏️ Producto actualizado correctamente", "info")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin/edit_product.html", product=product, categories=categories)


@app.route("/admin/product/<int:id>/delete")
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash("🗑️ Producto eliminado correctamente", "danger")
    return redirect(url_for("admin_dashboard"))

# ------------------------
# DATOS INICIALES (opcional para la demo)
# ------------------------

with app.app_context():
    if not Category.query.first():
        ropa = Category(name="Ropa", description="Prendas de vestir")
        tech = Category(name="Tecnología", description="Gadgets y accesorios")
        db.session.add_all([ropa, tech])
        db.session.commit()

        sample_products = [
            Product(
                name="Camiseta",
                description="Camiseta de algodón suave y cómoda.",
                price=15.99,
                category_id=ropa.id,
                image="/static/uploads/default-shirt.jpg"
            ),
            Product(
                name="Auriculares Bluetooth",
                description="Sonido de alta calidad y batería de larga duración.",
                price=39.99,
                category_id=tech.id,
                image="/static/uploads/default-headphones.jpg"
            ),
        ]
        db.session.add_all(sample_products)
        db.session.commit()
        print("✅ Datos iniciales creados correctamente")

# ------------------------
# EJECUCIÓN DEL SERVIDOR
# ------------------------

if __name__ == "__main__":
    app.run(debug=True)



