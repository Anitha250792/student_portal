from flask import Flask, render_template, redirect, url_for, flash
from flask_mail import Mail, Message
from models import db, Student
from forms import RegistrationForm
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail = Mail(app)

with app.app_context():
    db.create_all()

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Student Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        student = Student(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            course=form.course.data
        )
        db.session.add(student)
        db.session.commit()
        flash('Registration successful! Await admin approval.', 'success')
        return redirect(url_for('index'))
    return render_template('register.html', form=form)

# Admin Panel
@app.route('/admin')
def admin():
    students = Student.query.all()
    return render_template('admin.html', students=students)

# Approve Student
@app.route('/approve/<int:student_id>')
def approve(student_id):
    student = Student.query.get_or_404(student_id)
    student.status = 'Approved'
    db.session.commit()

    try:
        # Send Email Notification
        msg = Message(
            subject='Admission Approved',
            sender=app.config['MAIL_USERNAME'],
            recipients=[student.email]
        )
        msg.body = f"Hello {student.name},\n\nYour admission for {student.course} has been approved!"
        mail.send(msg)
        flash(f"{student.name} has been approved and notified via email.", 'success')
    except Exception as e:
        flash(f"{student.name} approved, but email could not be sent: {str(e)}", 'warning')

    return redirect(url_for('admin'))

# Reject Student
@app.route('/reject/<int:student_id>')
def reject(student_id):
    student = Student.query.get_or_404(student_id)
    student.status = 'Rejected'
    db.session.commit()

    try:
        # Send Email Notification
        msg = Message(
            subject='Admission Rejected',
            sender=app.config['MAIL_USERNAME'],
            recipients=[student.email]
        )
        msg.body = f"Hello {student.name},\n\nYour admission for {student.course} has been rejected."
        mail.send(msg)
        flash(f"{student.name} has been rejected and notified via email.", 'warning')
    except Exception as e:
        flash(f"{student.name} rejected, but email could not be sent: {str(e)}", 'warning')

    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
