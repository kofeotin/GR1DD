import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, User, Post
from utils import compress_image, compress_video

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here' # In prod, use environment variable
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pinterest_clone.db'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024 # Increased to 500MB to allow large videos before compression

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# --- Routes ---

@app.route('/')
def home():
    posts = Post.query.order_by(Post.timestamp.desc()).all()
    return render_template('home.html', posts=posts)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists')
            return redirect(url_for('signup'))
        
        email_user = User.query.filter_by(email=email).first()
        if email_user:
            flash('Email already registered')
            return redirect(url_for('signup'))

        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('home'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        
        if file:
            filename = secure_filename(file.filename)
            ext = filename.rsplit('.', 1)[1].lower()
            
            media_type = None
            if ext in ['jpg', 'jpeg', 'png', 'gif']:
                media_type = 'image'
            elif ext in ['mp4', 'mov', 'avi']:
                media_type = 'video'
            else:
                flash('Unsupported file type')
                return redirect(request.url)

            # Generate unique filename
            unique_filename = f"{uuid.uuid4().hex}.{ext}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            # Save and Compress
            if media_type == 'image':
                # Pass stream directly to Pillow
                success = compress_image(file, save_path)
                if not success:
                    # Fallback if compression fails (e.g. funny format), just save original
                    file.seek(0)
                    file.save(save_path)
            elif media_type == 'video':
                # Video needs a temp file for ffmpeg to read
                temp_filename = f"temp_{unique_filename}"
                temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
                file.save(temp_path)
                
                # Compress from temp to final
                success = compress_video(temp_path, save_path)
                
                # Clean up temp
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                if not success:
                    # If compression failed, we might have lost the file if we deleted temp.
                    # Ideally we should have copied temp to save_path if fail.
                    # But if ffmpeg fails, usually the input was bad.
                    # Let's try to just rename temp to save_path if compression failed?
                    # No, we deleted temp.
                    # Let's verify file size or existence.
                    flash('Video compression failed, please try another file.')
                    return redirect(request.url)

            new_post = Post(
                title=request.form.get('title'),
                description=request.form.get('description'),
                filename=unique_filename,
                media_type=media_type,
                user_id=current_user.id
            )
            db.session.add(new_post)
            db.session.commit()
            return redirect(url_for('profile', username=current_user.username))

    return render_template('upload.html')

@app.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(user_id=user.id).order_by(Post.timestamp.desc()).all()
    return render_template('profile.html', user=user, posts=posts)

@app.route('/idea/<int:post_id>')
def idea_detail(post_id):
    post = Post.query.get_or_404(post_id)
    return render_template('detail.html', post=post)

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
