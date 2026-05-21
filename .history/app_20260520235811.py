# RAHMAD STEVANI IRAWAN - 51422347

from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt
)
import os
from werkzeug.utils import secure_filename
app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ==================================================
# KONFIGURASI DATABASE
# ==================================================
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/sekolah_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'secret123'

db = SQLAlchemy(app)
jwt = JWTManager(app)


# ==================================================
# MODEL USER
# ==================================================
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(50))


# ==================================================
# HOME PAGE
# ==================================================
@app.route('/')
def home():
    return render_template('index.html')


# ==================================================
# LOGIN PAGE
# ==================================================
@app.route('/login-page')
def login_page():
    return render_template('login.html')


# ==================================================
# DASHBOARD PAGE
# ==================================================
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


# ==================================================
# ADMIN PAGE
# ==================================================
@app.route('/admin-page')
def admin_page_html():

    total_users = User.query.count()

    total_teachers = User.query.filter_by(
        role="teacher"
    ).count()

    total_students = User.query.filter_by(
        role="student"
    ).count()

    return render_template(
        'admin.html',
        total_users=total_users,
        total_teachers=total_teachers,
        total_students=total_students
    )


# ==================================================
# USER PAGE
# ==================================================
@app.route('/users-page')
def user_page_html():

    users = User.query.all()

    return render_template(
        'user.html',
        users=users
    )

# ==================================================
# MODEL NILAI
# ==================================================
class Grade(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id')
    )

    subject = db.Column(db.String(100))

    score = db.Column(db.Integer)


# ==================================================
# MODEL MATERI
# ==================================================
class Material(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200))

    description = db.Column(db.String(300))

    filename = db.Column(db.String(300))


# ==================================================
# TEACHER PAGE
# ==================================================
@app.route('/teacher-page')
def teacher_page_html():

    teachers = User.query.filter_by(
        role="teacher"
    ).all()

    return render_template(
        'teacher.html',
        teachers=teachers
    )


# ==================================================
# STUDENT PAGE
# ==================================================
@app.route('/student-page/<username>')
def student_page_html(username):

    user = User.query.filter_by(
        username=username
    ).first()

    return render_template(
        'student.html',
        user=user
    )

# ==================================================
# STUDENT PROFILE PAGE
# ==================================================
@app.route('/student-profile-page/<username>')
def student_profile_page(username):

    user = User.query.filter_by(
        username=username
    ).first()

    return render_template(
        'student_profile.html',
        user=user
    
    )


# ==================================================
# STUDENT GRADES PAGE
# ==================================================
@app.route('/student-grades-page/<username>')
def student_grades_page(username):

    user = User.query.filter_by(
        username=username
    ).first()

    grades = Grade.query.filter_by(
        student_id=user.id
    ).all()

    return render_template(
        'student_grades.html',
        grades=grades,
        user=user
        
    )


# ==================================================
# STUDENT MATERIALS PAGE
# ==================================================
@app.route('/student-materials-page/<username>')
def student_materials_page(username):

    user = User.query.filter_by(
        username=username
    ).first()

    materials = Material.query.all()

    return render_template(
        'student_materials.html',
        materials=materials,
        user=user
    )

# ==================================================
# SAVE MATERIAL
# ==================================================
@app.route('/save-material', methods=['POST'])
def save_material():

    title = request.form['title']
    description = request.form['description']

    file = request.files['file']

    filename = secure_filename(file.filename)

    filepath = os.path.join(
        app.config['UPLOAD_FOLDER'],
        filename
    )

    file.save(filepath)

    new_material = Material(
        title=title,
        description=description,
        filename=filename
    )

    db.session.add(new_material)
    db.session.commit()

    return redirect('/teacher/material')


# ==================================================
# ROLE CHECKER
# ==================================================
def role_required(allowed_roles):

    def wrapper(fn):

        @jwt_required()
        def decorator(*args, **kwargs):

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


# ==================================================
# REGISTER
# ==================================================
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


# ==================================================
# LOGIN
# ==================================================
@app.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Data kosong"
        }), 400

    username = data['username']
    password = data['password']

    user = User.query.filter_by(
        username=username,
        password=password
    ).first()

    if not user:

        return jsonify({
            "message": "Login gagal"
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "username": user.username,
            "role": user.role
        }
    )

    return jsonify({
        "token": access_token,
        "username": user.username,
        "role": user.role
    })

# ==================================================
# ADMIN ENDPOINTS
# ==================================================

# Dashboard Admin
@app.route('/admin/dashboard')
@role_required(["admin"])
def admin_dashboard():

    return jsonify({
        "message": "Dashboard Admin"
    })


# Lihat Semua User
@app.route('/admin/users')
@role_required(["admin"])
def admin_users():

    users = User.query.all()

    result = []

    for user in users:

        result.append({
            "id": user.id,
            "username": user.username,
            "role": user.role
        })

    return jsonify(result)


# Hapus User
@app.route('/admin/delete/<int:id>', methods=['DELETE'])
@role_required(["admin"])
def delete_user(id):

    user = User.query.get(id)

    if not user:

        return jsonify({
            "message": "User tidak ditemukan"
        }), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "message": "User berhasil dihapus"
    })

# ==================================================
# DATA GURU PAGE
# ==================================================
@app.route('/teachers-data')
def teachers_data():

    teachers = User.query.filter_by(
        role="teacher"
    ).all()

    return render_template(
        'teacher_data.html',
        teachers=teachers
    )


# ==================================================
# DATA SISWA PAGE
# ==================================================
@app.route('/students-data')
def students_data():

    students = User.query.filter_by(
        role="student"
    ).all()

    return render_template(
        'student_data.html',
        students=students
    )

# ==================================================
# DELETE USER HTML
# ==================================================
@app.route('/delete-user/<int:id>')
def delete_user_html(id):

    user = User.query.get(id)

    if user:
        db.session.delete(user)
        db.session.commit()

    return redirect('/users-page')

# ==================================================
# TEACHER ENDPOINTS
# ==================================================

# Lihat Data Siswa
@app.route('/teacher/students')
def teacher_students():

    students = User.query.filter_by(
        role="student"
    ).all()

    return render_template(
        'teacher_students.html',
        students=students
    )




# Input Nilai
@app.route('/teacher/grade')
def teacher_grade():

    students = User.query.filter_by(
        role="student"
    ).all()

    return render_template(
        'teacher_grade.html',
        students=students
    )

# Upload Materi
@app.route('/teacher/material')
def teacher_material():

    return render_template(
        'teacher_material.html'
    )

# ==================================================
# SAVE GRADE
# ==================================================
@app.route('/save-grade', methods=['POST'])
def save_grade():

    student_id = request.form['student_id']
    subject = request.form['subject']
    score = request.form['score']

    new_grade = Grade(
        student_id=student_id,
        subject=subject,
        score=score
    )

    db.session.add(new_grade)
    db.session.commit()

    return redirect('/teacher/grade')

# ==================================================
# STUDENT ENDPOINTS
# ==================================================

# Profil Siswa
@app.route('/student/profile')
@role_required(["student", "teacher", "admin"])
def student_profile():

    claims = get_jwt()

    return jsonify({
        "username": claims["username"],
        "role": claims["role"]
    })


# Lihat Nilai
@app.route('/student/grades')
@role_required(["student", "teacher", "admin"])
def student_grades():

    return jsonify({
        "message": "Daftar nilai siswa"
    })


# Lihat Materi
@app.route('/student/materials')
@role_required(["student", "teacher", "admin"])
def student_materials():

    return jsonify({
        "message": "Materi pembelajaran"
    })


# ==================================================
# MAIN
# ==================================================
if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)