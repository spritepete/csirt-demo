# CSIRT Demo Application - Main Flask App
from flask import Flask, render_template, session, redirect, url_for, request, flash
from functools import wraps
from models import db, User, CIMCase, INCIncident, INVInvestigation
from cim_routes import init_cim_routes
from inc_routes import init_inc_routes
from inv_routes import init_inv_routes
from user_routes import init_user_routes

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///csirt_demo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'csirt-demo-secret-key-2025'

db.init_app(app)

# ==================== AUTHENTICATION ====================

def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page - simplified authentication (username only)"""
    if request.method == 'POST':
        username = request.form.get('username')
        
        user = User.query.get(username)
        if user and user.active:
            session['username'] = user.username
            session['full_name'] = user.full_name
            session['role'] = user.role
            session['email'] = user.email
            
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            # Redirect to 'next' parameter or home
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    username = session.get('full_name', 'User')
    session.clear()
    flash(f'Goodbye, {username}! You have been logged out.', 'info')
    return redirect(url_for('login'))

# ==================== MAIN ROUTES ====================

# Initialize route modules
init_cim_routes(app)
init_inc_routes(app)
init_inv_routes(app)
init_user_routes(app)


@app.route('/')
@login_required
def index():
    """Main dashboard showing all apps"""
    current_user = session.get('username')
    
    # Overall stats
    stats = {
        'cim_open': CIMCase.query.filter(
            CIMCase.status.in_(['new', 'open', 'awaiting_reporter', 'awaiting_analyst'])
        ).count(),
        'inc_active': INCIncident.query.filter(
            INCIncident.status.in_(['active', 'in_progress'])
        ).count(),
        'inv_pending': INVInvestigation.query.filter(
            INVInvestigation.status.in_(['sent', 'acknowledged', 'in_progress'])
        ).count()
    }
    
    # User-specific stats (My Items)
    my_stats = {
        'my_cim': CIMCase.query.filter_by(assigned_to=current_user).count(),
        'my_inc': INCIncident.query.filter_by(assigned_to=current_user).count(),
        'my_inv': INVInvestigation.query.filter_by(assigned_to=current_user).count(),
        'unassigned_cim': CIMCase.query.filter_by(assigned_to=None).count(),
        'unassigned_inc': INCIncident.query.filter_by(assigned_to=None).count(),
        'unassigned_inv': INVInvestigation.query.filter_by(assigned_to=None).count()
    }
    
    return render_template('index.html', stats=stats, my_stats=my_stats)


if __name__ == '__main__':
    import argparse
    import os

    parser = argparse.ArgumentParser(description='Run CSIRT demo app')
    parser.add_argument('--host', default=os.environ.get('HOST', '127.0.0.1'), help='Host interface to bind')
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', 5002)), help='Port to bind')
    parser.add_argument('--debug', action='store_true', default=False, help='Enable debug mode')
    args = parser.parse_args()

    with app.app_context():
        db.create_all()
    app.run(debug=args.debug or app.debug, host=args.host, port=args.port)
