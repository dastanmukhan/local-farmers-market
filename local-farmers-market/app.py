from flask import Flask, request, render_template, redirect, url_for, session, flash, jsonify
import os
import mysql.connector
from mysql.connector import Error
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key'

UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


def create_connection_aitu():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Dastan06.",
            database="aitu_database"
        )
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"Error connecting to aitu_database: {e}")
    return None


def create_connection_market():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Dastan06.",
            database="market_database"
        )
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"Error connecting to market_database: {e}")
    return None


@app.route('/')
def index():
    if 'user_id' in session:
        return render_template('index.html')
    return redirect(url_for('login'))


@app.route('/register.html', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = create_connection_aitu()
        if conn:
            try:
                cursor = conn.cursor()
                # Проверяем, существует ли пользователь
                cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
                existing_user = cursor.fetchone()

                if existing_user:
                    flash("Пользователь с таким email уже существует.")
                    return redirect(url_for('register'))

                # Добавляем нового пользователя
                cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, password))
                conn.commit()
                flash("Регистрация прошла успешно!")
                return redirect(url_for('login'))
            except mysql.connector.Error as e:
                flash("Ошибка при регистрации.")
                print(f"Ошибка: {e}")
            finally:
                cursor.close()
                conn.close()

    return render_template('register.html')


@app.route('/login.html', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = create_connection_aitu()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user and user[2] == password:
                session['user_id'] = user[0]
                return redirect(url_for('index'))
            else:
                flash("Invalid credentials.")
                return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/contact.html')
def contact():
    return render_template('contact.html')


@app.route('/products.html')
def products():
    return render_template('products.html')


@app.route('/producers.html')
def producers():
    return render_template('producers.html')

@app.route('/post', methods=['POST'])
def post_order():
    # Здесь вы можете обработать заказ, например, сохранить его в базе данных
    return render_template('post.html')


# Страница доставки
@app.route('/delivery.html')
def delivery():
    return render_template('delivery.html')


@app.route('/market.html')
def market():
    conn = create_connection_market()
    items = []
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items")
        items = cursor.fetchall()
        cursor.close()
        conn.close()

    return render_template('market.html', items=items)


@app.route('/admin.html', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        # Получаем данные из формы
        name = request.form['name']
        price = request.form['price']
        image = request.files['image']

        # Проверяем, загрузил ли пользователь изображение
        if image:
            # Генерируем безопасное имя файла
            filename = secure_filename(image.filename)
            image_path = os.path.join(UPLOAD_FOLDER, filename)
            # Сохраняем файл в папку static/uploads
            image.save(image_path)

            # Сохраняем данные в базу
            conn = create_connection_market()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO items (name, price, image_url) VALUES (%s, %s, %s)",
                        (name, price, f"/{image_path}")  # Сохраняем путь в базе
                    )
                    conn.commit()
                    flash("Товар успешно добавлен!")
                except Error as e:
                    flash("Ошибка при добавлении товара.")
                    print(f"Ошибка: {e}")
                finally:
                    cursor.close()
                    conn.close()

        return redirect(url_for('admin'))

    # Если метод GET: получаем список товаров
    conn = create_connection_market()
    items = []
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items")
        items = cursor.fetchall()
        cursor.close()
        conn.close()

    # Передаем список товаров в шаблон admin.html
    return render_template('admin.html', items=items)


@app.route('/delete_item/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    # Удаляем товар из базы данных
    conn = create_connection_market()
    if conn:
        try:
            cursor = conn.cursor()
            # Удаляем запись из базы
            cursor.execute("DELETE FROM items WHERE id = %s", (item_id,))
            conn.commit()
            return jsonify({"success": True, "message": "Товар успешно удален!"}), 200
        except Error as e:
            print(f"Ошибка: {e}")
            return jsonify({"success": False, "message": "Ошибка при удалении товара."}), 500
        finally:
            cursor.close()
            conn.close()
    return jsonify({"success": False, "message": "Ошибка подключения к базе данных."}), 500

@app.route('/get_updated_products', methods=['GET'])
def get_updated_products():
    conn = create_connection_market()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            # Запрос для получения всех товаров
            cursor.execute("SELECT id, name, description, image_url, price FROM items")
            products = cursor.fetchall()
            return jsonify({"items": products}), 200
        except Error as e:
            print(f"Ошибка: {e}")
            return jsonify({"success": False, "message": "Ошибка при получении данных."}), 500
        finally:
            cursor.close()
            conn.close()
    return jsonify({"success": False, "message": "Ошибка подключения к базе данных."}), 500


if __name__ == '__main__':
    app.run(debug=True)






