from flask import render_template, request, redirect, url_for, flash, session
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from app.web import bp
from app.models.user import User, UserRole
from app import db
from functools import wraps

@bp.route('/auth/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication handler"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        # Call API to authenticate
        import requests
        api_url = url_for('api.login', _external=True)
        try:
            response = requests.post(api_url, json={'email': email, 'password': password})
            if response.status_code == 200:
                data = response.json()
                user = data.get('user')
                session['user_id'] = user['id']
                session['role'] = user['role']  # Already value if from API, but ensure it's always the enum value
                flash('Login successful!', 'success')
                # Redirect based on role
                role = user['role']
                if role in ['housekeeping_supervisor', 'manager']:
                    return redirect(url_for('web.supervisor_dashboard'))
                elif role == 'front_office':
                    return redirect(url_for('web.front_office_dashboard'))
                elif role in ['maintenance_staff', 'maintenance_supervisor']:
                    return redirect(url_for('web.maintenance_dashboard'))
                elif role == 'housekeeping_staff':
                    return redirect(url_for('web.housekeeping_dashboard'))
                else:
                    return redirect(url_for('web.supervisor_dashboard'))
            else:
                flash(response.json().get('msg', 'Login failed.'), 'error')
        except Exception as e:
            flash('Login error: ' + str(e), 'error')
    return render_template('auth/login.html')

@bp.route('/auth/register')
def register():
    """Registration page"""
    return render_template('auth/register.html')

@bp.route('/auth/logout')
def logout():
    """Logout and redirect to login"""
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('web.login'))

@bp.route('/dashboard')
def dashboard():
    """Main dashboard - redirects based on user role"""
    # For web routes, we'll redirect to login if no token
    return redirect(url_for('web.login'))

def require_auth(roles=None):
    """Decorator to require authentication for web routes"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            print(f"🔍 AUTH CHECK: Accessing {request.endpoint}")
            print(f"🔍 Session data: {dict(session)}")
            
            try:
                # Check if user is in session
                user_id = session.get('user_id')
                user_role = session.get('role')
                
                print(f"🔍 User ID from session: {user_id}")
                print(f"🔍 User role from session: {user_role}")
                
                if not user_id:
                    print("❌ No user_id in session, redirecting to login")
                    flash('Please log in to access this page.', 'warning')
                    return redirect(url_for('web.login'))
                
                # Try to get user from database
                user = User.query.get(user_id)
                
                if not user:
                    print(f"❌ User {user_id} not found in database")
                    session.clear()  # Clear invalid session
                    flash('User session expired. Please log in again.', 'warning')
                    return redirect(url_for('web.login'))
                
                if not user.is_active:
                    print(f"❌ User {user_id} is not active")
                    session.clear()
                    flash('Your account is inactive. Please contact support.', 'error')
                    return redirect(url_for('web.login'))
                
                # Check role requirements
                if roles:
                    # Convert string role to enum if needed
                    user_role_enum = user.role
                    if isinstance(user_role_enum, str):
                        try:
                            user_role_enum = UserRole(user_role_enum)
                        except ValueError:
                            print(f"❌ Invalid role in session: {user_role_enum}")
                            session.clear()
                            flash('Invalid session. Please log in again.', 'error')
                            return redirect(url_for('web.login'))
                    
                    # Check if user has required role
                    required_roles = roles if isinstance(roles, list) else [roles]
                    if user_role_enum not in required_roles:
                        print(f"❌ User role {user_role_enum} not in required roles {required_roles}")
                        flash('You do not have permission to access this page.', 'error')
                        return redirect(url_for('web.dashboard'))
                
                print(f"✅ Auth successful for user {user_id}")
                
                # Pass user to the route function
                return f(user=user, *args, **kwargs)
                
            except Exception as e:
                print(f"❌ Auth error: {e}")
                session.clear()  # Clear session on any error
                flash('Authentication error. Please log in again.', 'error')
                return redirect(url_for('web.login'))
        
        return decorated_function
    return decorator



# Simpler login_required decorator for basic authentication
def login_required(f):
    """Basic login requirement without role checking"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        print(f"🔍 LOGIN_REQUIRED: Checking {request.endpoint}")
        
        user_id = session.get('user_id')
        if not user_id:
            print("❌ No user_id in session")
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('web.login'))
        
        # Verify user exists and is active
        user = User.query.get(user_id)
        if not user or not user.is_active:
            print(f"❌ User {user_id} not found or inactive")
            session.clear()
            flash('Session expired. Please log in again.', 'warning')
            return redirect(url_for('web.login'))
        
        print(f"✅ LOGIN_REQUIRED: User {user_id} authenticated")
        return f(*args, **kwargs)
    
    return decorated_function

# Role-specific decorators for common roles
def supervisor_required(f):
    """Require supervisor or manager role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        return require_auth([UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])(f)(*args, **kwargs)
    return decorated_function

def maintenance_required(f):
    """Require maintenance role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        return require_auth([UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])(f)(*args, **kwargs)
    return decorated_function



# Add a route to handle successful login redirect
@bp.route('/login-success')
def login_success():
    """Handle successful API login and redirect to appropriate dashboard"""
    # Get user info from query parameters (passed from login page)
    user_role = request.args.get('role')
    user_id = request.args.get('user_id')

    if user_id:
        session['user_id'] = int(user_id)
    if user_role:
        try:
            session['role'] = UserRole(user_role).value
        except Exception:
            session['role'] = user_role

    # Redirect based on user role
    if user_role in ['housekeeping_supervisor', 'manager']:
        return redirect(url_for('web.supervisor_dashboard'))
    elif user_role == 'front_office':
        return redirect(url_for('web.front_office_dashboard'))
    elif user_role in ['maintenance_staff', 'maintenance_supervisor']:
        return redirect(url_for('web.maintenance_dashboard'))
    elif user_role == 'housekeeping_staff':
        return redirect(url_for('web.housekeeping_dashboard'))
    else:
        return redirect(url_for('web.supervisor_dashboard'))  # Default to supervisor