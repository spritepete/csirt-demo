# User Management Routes
from flask import request, jsonify, render_template, flash, redirect, url_for, session
from models import db, User, CIMCase, INCIncident, INVInvestigation
from datetime import datetime
from functools import wraps


def calculate_workload_statistics(cim_cases, inc_incidents, inv_investigations):
    """
    Calculate detailed workload statistics for a user
    
    Args:
        cim_cases: List of CIM cases assigned to user
        inc_incidents: List of INC incidents assigned to user
        inv_investigations: List of INV investigations assigned to user
    
    Returns:
        Dictionary with detailed workload statistics
    """
    
    # CIM Statistics
    cim_stats = {
        'total': len(cim_cases),
        'by_status': {},
        'by_priority': {},
        'active': 0  # Not closed
    }
    
    for case in cim_cases:
        # Count by status
        status = case.status
        cim_stats['by_status'][status] = cim_stats['by_status'].get(status, 0) + 1
        
        # Count by priority
        priority = case.priority
        cim_stats['by_priority'][priority] = cim_stats['by_priority'].get(priority, 0) + 1
        
        # Count active (not closed)
        if status != 'closed':
            cim_stats['active'] += 1
    
    # INC Statistics
    inc_stats = {
        'total': len(inc_incidents),
        'by_status': {},
        'by_severity': {},
        'active': 0  # Not resolved
    }
    
    for incident in inc_incidents:
        # Count by status
        status = incident.status
        inc_stats['by_status'][status] = inc_stats['by_status'].get(status, 0) + 1
        
        # Count by severity
        severity = incident.severity
        inc_stats['by_severity'][severity] = inc_stats['by_severity'].get(severity, 0) + 1
        
        # Count active (not resolved)
        if status != 'resolved':
            inc_stats['active'] += 1
    
    # INV Statistics
    inv_stats = {
        'total': len(inv_investigations),
        'by_status': {},
        'active': 0  # Not completed
    }
    
    for investigation in inv_investigations:
        # Count by status
        status = investigation.status
        inv_stats['by_status'][status] = inv_stats['by_status'].get(status, 0) + 1
        
        # Count active (not completed)
        if status != 'completed':
            inv_stats['active'] += 1
    
    # Overall Statistics
    total_assigned = cim_stats['total'] + inc_stats['total'] + inv_stats['total']
    total_active = cim_stats['active'] + inc_stats['active'] + inv_stats['active']
    
    return {
        'cim': cim_stats,
        'inc': inc_stats,
        'inv': inv_stats,
        'total_assigned': total_assigned,
        'total_active': total_active,
        'total_closed': total_assigned - total_active
    }


def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Admin privileges required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


def init_user_routes(app):
    """Initialize user management routes"""
    
    # ==================== USER LIST & DASHBOARD ====================
    
    @app.route('/users')
    def user_list():
        """User list page - accessible to all logged-in users"""
        users = User.query.order_by(User.created_at.desc()).all()
        
        # Calculate statistics for each user
        user_stats = []
        for user in users:
            stats = {
                'user': user,
                'cim_count': CIMCase.query.filter_by(assigned_to=user.username).count(),
                'inc_count': INCIncident.query.filter_by(assigned_to=user.username).count(),
                'inv_count': INVInvestigation.query.filter_by(assigned_to=user.username).count()
            }
            stats['total_workload'] = stats['cim_count'] + stats['inc_count'] + stats['inv_count']
            user_stats.append(stats)
        
        return render_template('user_list.html', user_stats=user_stats)
    
    
    @app.route('/users/<username>')
    def user_detail(username):
        """User detail page - view user profile and assigned items with enhanced statistics"""
        user = User.query.get_or_404(username)
        
        # Get assigned items
        assigned_cim = CIMCase.query.filter_by(assigned_to=username).order_by(CIMCase.created_at.desc()).all()
        assigned_inc = INCIncident.query.filter_by(assigned_to=username).order_by(INCIncident.created_at.desc()).all()
        assigned_inv = INVInvestigation.query.filter_by(assigned_to=username).order_by(INVInvestigation.created_at.desc()).all()
        
        # Calculate enhanced workload statistics
        workload_stats = calculate_workload_statistics(assigned_cim, assigned_inc, assigned_inv)
        
        return render_template('user_detail.html', 
                             user=user, 
                             workload=workload_stats,
                             assigned_cim=assigned_cim,
                             assigned_inc=assigned_inc,
                             assigned_inv=assigned_inv)
    
    
    # ==================== USER PROFILE (OWN PROFILE) ====================
    
    @app.route('/profile')
    def my_profile():
        """Current user's profile page"""
        username = session.get('username')
        if not username:
            flash('Please log in to view your profile.', 'warning')
            return redirect(url_for('login'))
        
        return redirect(url_for('user_detail', username=username))
    
    
    # ==================== USER CREATION ====================
    
    @app.route('/api/users/create', methods=['POST'])
    @admin_required
    def api_create_user():
        """Create a new user (admin only)"""
        try:
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['username', 'full_name', 'role', 'email', 'password']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({'error': f'Missing required field: {field}'}), 400
            
            # Check if username already exists
            if User.query.get(data['username']):
                return jsonify({'error': 'Username already exists'}), 400
            
            # Check if email already exists
            if User.query.filter_by(email=data['email']).first():
                return jsonify({'error': 'Email already exists'}), 400
            
            # Validate role
            valid_roles = ['analyst1', 'analyst2', 'analyst3', 'admin']
            if data['role'] not in valid_roles:
                return jsonify({'error': f'Invalid role. Must be one of: {", ".join(valid_roles)}'}), 400
            
            # Create user
            user = User(
                username=data['username'],
                full_name=data['full_name'],
                role=data['role'],
                email=data['email'],
                login_password=data['password'],  # In production, hash this!
                active=data.get('active', True)
            )
            
            db.session.add(user)
            db.session.commit()
            
            return jsonify({
                'message': f'User {user.username} created successfully',
                'username': user.username
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== USER EDITING ====================
    
    @app.route('/api/users/<username>/edit', methods=['POST'])
    @admin_required
    def api_edit_user(username):
        """Edit user details (admin only)"""
        try:
            user = User.query.get_or_404(username)
            data = request.get_json()
            
            # Update fields if provided
            if 'full_name' in data:
                user.full_name = data['full_name']
            
            if 'role' in data:
                valid_roles = ['analyst1', 'analyst2', 'analyst3', 'admin']
                if data['role'] not in valid_roles:
                    return jsonify({'error': f'Invalid role. Must be one of: {", ".join(valid_roles)}'}), 400
                user.role = data['role']
            
            if 'email' in data:
                # Check if email is taken by another user
                existing = User.query.filter_by(email=data['email']).first()
                if existing and existing.username != username:
                    return jsonify({'error': 'Email already exists'}), 400
                user.email = data['email']
            
            if 'active' in data:
                user.active = data['active']
            
            db.session.commit()
            
            return jsonify({
                'message': f'User {username} updated successfully',
                'username': user.username
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== PASSWORD CHANGE ====================
    
    @app.route('/api/users/<username>/change-password', methods=['POST'])
    def api_change_password(username):
        """Change user password - users can change own password, admin can change any"""
        try:
            user = User.query.get_or_404(username)
            data = request.get_json()
            
            current_user = session.get('username')
            is_admin = session.get('role') == 'admin'
            
            # Check permissions
            if current_user != username and not is_admin:
                return jsonify({'error': 'Unauthorized'}), 403
            
            # If changing own password, verify current password
            if current_user == username and not is_admin:
                if not data.get('current_password'):
                    return jsonify({'error': 'Current password required'}), 400
                if user.login_password != data['current_password']:
                    return jsonify({'error': 'Current password incorrect'}), 401
            
            # Validate new password
            if not data.get('new_password'):
                return jsonify({'error': 'New password required'}), 400
            
            if len(data['new_password']) < 6:
                return jsonify({'error': 'Password must be at least 6 characters'}), 400
            
            # Update password
            user.login_password = data['new_password']  # In production, hash this!
            db.session.commit()
            
            return jsonify({
                'message': 'Password changed successfully'
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== USER ACTIVATION/DEACTIVATION ====================
    
    @app.route('/api/users/<username>/toggle-status', methods=['POST'])
    @admin_required
    def api_toggle_user_status(username):
        """Activate or deactivate a user (admin only)"""
        try:
            user = User.query.get_or_404(username)
            
            # Cannot deactivate yourself
            if username == session.get('username'):
                return jsonify({'error': 'Cannot deactivate your own account'}), 400
            
            user.active = not user.active
            db.session.commit()
            
            status = 'activated' if user.active else 'deactivated'
            return jsonify({
                'message': f'User {username} {status} successfully',
                'active': user.active
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== USER DELETION ====================
    
    @app.route('/api/users/<username>/delete', methods=['POST'])
    @admin_required
    def api_delete_user(username):
        """Delete a user (admin only) - WARNING: This will unassign all items"""
        try:
            user = User.query.get_or_404(username)
            
            # Cannot delete yourself
            if username == session.get('username'):
                return jsonify({'error': 'Cannot delete your own account'}), 400
            
            # Unassign all items
            CIMCase.query.filter_by(assigned_to=username).update({'assigned_to': None, 'assignment_date': None})
            INCIncident.query.filter_by(assigned_to=username).update({'assigned_to': None, 'assignment_date': None})
            INVInvestigation.query.filter_by(assigned_to=username).update({'assigned_to': None, 'assignment_date': None})
            
            # Delete user
            db.session.delete(user)
            db.session.commit()
            
            return jsonify({
                'message': f'User {username} deleted successfully'
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    
    # ==================== ASSIGNMENT ENDPOINTS ====================
    
    @app.route('/api/users/list-for-assignment', methods=['GET'])
    def api_list_users_for_assignment():
        """Get list of active users for assignment dropdowns"""
        users = User.query.filter_by(active=True).order_by(User.full_name).all()
        
        user_list = [{
            'username': u.username,
            'full_name': u.full_name,
            'role': u.role,
            'email': u.email
        } for u in users]
        
        return jsonify({'users': user_list}), 200
    
    
    @app.route('/api/users/workload-stats', methods=['GET'])
    def api_user_workload_stats():
        """Get workload statistics for all users"""
        users = User.query.filter_by(active=True).all()
        
        stats = []
        for user in users:
            stats.append({
                'username': user.username,
                'full_name': user.full_name,
                'role': user.role,
                'cim_count': CIMCase.query.filter_by(assigned_to=user.username).count(),
                'inc_count': INCIncident.query.filter_by(assigned_to=user.username).count(),
                'inv_count': INVInvestigation.query.filter_by(assigned_to=user.username).count()
            })
        
        return jsonify(stats), 200
