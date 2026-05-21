from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)

app = Flask(__name__)

# Koneksi MySQL XAMPP
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/sekolah_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'secret123'

db = SQLAlchemy(app)
jwt = JWTManager(app)


# ======================
# MODEL USER
# ======================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.String(50))


# ======================
# ROLE CHECKER
# ======================
def role_required(allowed_roles):
    def wrapper(fn):

        @jwt_required()
        def decorator(*args, **kwargs):
            current_user = get_jwt_identity()

            if current_user['role'] not in allowed_roles:
                return jsonify({
                    "message": "Access denied"
                }), 403

            return fn(*args, **kwargs)

        decorator.__name__ = fn.__name__
        return decorator

    return wrapper


# ======================
# REGISTER USER
# ======================
@app.route('/register', methods=['POST'])
def register():

    data = request.json

    user = User(
        username=data['username'],
        password=data['password'],
        role=data['role']
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "User created"
    })


# ======================
# LOGIN
# ======================
@app.route('/login', methods=['POST'])
def login():

    data = request.json

    user = User.query.filter_by(
        username=data['username'],
        password=data['password']
    ).first()

    if not user:
        return jsonify({
            "message": "Login gagal"
        }), 401

    token = create_access_token(identity={
        "id": user.id,
        "username": user.username,
        "role": user.role
    })

    return jsonify({
        "token": token
    })


# ======================
# ADMIN ONLY
# ======================
@app.route('/admin', methods=['GET'])
@role_required(['admin'])
def admin_page():

    return jsonify({
        "message": "Selamat datang Admin"
    })


# ======================
# TEACHER + ADMIN
# ======================
@app.route('/teacher', methods=['GET'])
@role_required(['teacher', 'admin'])
def teacher_page():

    return jsonify({
        "message": "Data siswa"
    })


# ======================
# STUDENT + ALL
# ======================
@app.route('/student', methods=['GET'])
@role_required(['student', 'teacher', 'admin'])
def student_page():

    user = get_jwt_identity()

    return jsonify({
        "message": f"Profil {user['username']}"
    })


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True)