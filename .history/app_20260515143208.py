# RAHMAD STEVANI IRAWAN - 51422347

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

app = Flask(__name__)

# ======================
# KONFIGURASI DATABASE
# ======================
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
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(50))


# ======================
# HOME ROUTE
# ======================
@app.route('/')
def home():
    return jsonify({
        "message": "API Role Based Access Control berjalan!"
    })


# ======================
# ROLE CHECKER
# ======================
def role_required(allowed_roles):
    def wrapper(fn):

        @jwt_required()
        def decorator(*args, **kwargs):

            # Ambil claims dari JWT
            claims = get_jwt()
            user_role = claims["role"]

            if user_role not in allowed_roles:
                return jsonify({
                    "message": "Access denied"
                }), 403

            return fn(*args, **kwargs)

        decorator.__name__ = fn.__name__
        return decorator

    return wrapper


# ======================
# REGISTER
# ======================
@app.route('/register', methods=['POST'])
def register():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Data kosong"
        }), 400

    old_user = User.query.filter_by(
        username=data["username"]
    ).first()

    if old_user:
        return jsonify({
            "message": "Username sudah dipakai"
        }), 400

    new_user = User(
        username=data["username"],
        password=data["password"],
        role=data["role"]
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User berhasil dibuat"
    })


# ======================
# LOGIN
# ======================
@app.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    user = User.query.filter_by(
        username=data["username"],
        password=data["password"]
    ).first()

    if not user:
        return jsonify({
            "message": "Login gagal"
        }), 401

    # identity wajib string
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "username": user.username,
            "role": user.role
        }
    )

    return jsonify({
        "token": access_token
    })


# ======================
# ADMIN ONLY
# ======================
@app.route('/admin', methods=['GET'])
@role_required(["admin"])
def admin_page():

    return jsonify({
        "message": "Selamat datang Admin"
    })


# ======================
# TEACHER + ADMIN
# ======================
@app.route('/teacher', methods=['GET'])
@role_required(["admin", "teacher"])
def teacher_page():

    return jsonify({
        "message": "Halaman Teacher"
    })


# ======================
# STUDENT + ALL
# ======================
@app.route('/student', methods=['GET'])
@role_required(["admin", "teacher", "student"])
def student_page():

    claims = get_jwt()

    return jsonify({
        "message": f"Selamat datang {claims['username']}"
    })


# ======================
# MAIN
# ======================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)