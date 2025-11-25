from flask import render_template, request, redirect, url_for, flash, session, jsonify, current_app
from app.web import bp
from app.web.auth import require_auth
from app.models.user import User, UserRole
from app.models.room import Room
from app.models.work_order import WorkOrder, WorkOrderStatus, WorkOrderPriority, WorkOrderType
from app.models.guest_request import GuestRequest, RequestStatus
from app.services.work_order_service import WorkOrderService
from app import db
from datetime import datetime
import uuid

@bp.route('/maintenance/dashboard')
def maintenance_dashboard():
    """Maintenance dashboard page"""
    user_id = session.get('user_id')
    role = session.get('role')
    if not user_id or role not in ['maintenance_staff', 'maintenance_supervisor']:
        flash('Please log in as maintenance staff to access this page.', 'error')
        return redirect(url_for('web.login'))
    user = User.query.get(user_id)
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return render_template('maintenance/dashboard.html', user=user, current_time=current_time)

@bp.route('/maintenance/work-orders')
@require_auth(roles=[UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_work_orders(user):
    """Work orders list page"""
    return render_template('maintenance/work_orders.html', user=user)

@bp.route('/maintenance/guest-requests')
@require_auth(roles=[UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_guest_requests(user):
    """Guest requests assigned to maintenance staff"""
    return render_template('maintenance/guest_requests.html', user=user)

@bp.route('/maintenance/work-orders/new')
@require_auth(roles=[UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_work_orders_new(user):
    """New work order creation page"""
    # Get rooms for dropdown
    try:
        rooms = Room.query.filter_by(property_id=user.property_id).all() if user.property_id else []
    except Exception as e:
        current_app.logger.warning(f"Error fetching rooms: {e}")
        rooms = []
    
    return render_template('maintenance/new_work_order.html', user=user, rooms=rooms)

@bp.route('/maintenance/work-orders/new', methods=['POST'])
@require_auth(roles=[UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])
def create_work_order(user):
    """Handle work order creation with auto-assignment"""
    try:
        data = request.get_json() or request.form.to_dict()
        
        # Validate required fields
        if not data.get('title') or not data.get('description'):
            if request.is_json:
                return jsonify({'error': 'Title and description are required'}), 400
            else:
                flash('Title and description are required', 'error')
                return redirect(url_for('web.maintenance_work_orders_new'))
        
        # Generate unique ticket number
        ticket_number = f"WO-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        # Map form type to enum
        work_order_type = WorkOrderType.MAINTENANCE  # Default
        if data.get('type'):
            type_mapping = {
                'maintenance': WorkOrderType.MAINTENANCE,
                'electrical': WorkOrderType.MAINTENANCE,
                'plumbing': WorkOrderType.MAINTENANCE,
                'hvac': WorkOrderType.MAINTENANCE,
                'cleaning': WorkOrderType.HOUSEKEEPING,
                'security': WorkOrderType.MAINTENANCE,
                'emergency': WorkOrderType.EMERGENCY,
                'other': WorkOrderType.MAINTENANCE
            }
            work_order_type = type_mapping.get(data.get('type'), WorkOrderType.MAINTENANCE)
        
        # Create new work order
        work_order = WorkOrder(
            ticket_number=ticket_number,
            title=data.get('title'),
            description=data.get('description'),
            type=work_order_type,
            priority=WorkOrderPriority(data.get('priority', 'medium')),
            status=WorkOrderStatus.OPEN,
            room_id=int(data.get('room_id')) if data.get('room_id') else None,
            property_id=user.property_id or 1,
            created_by=user.id,
            estimated_duration=int(data.get('estimated_duration', 60))
        )
        
        db.session.add(work_order)
        db.session.commit()
        
        # Auto-assign the work order using existing service
        assignment_message = ""
        try:
            WorkOrderService.auto_assign_maintenance_work_order(work_order)
            if work_order.assigned_to:
                assignment_message = " and assigned to available staff"
            else:
                assignment_message = " (no staff available for auto-assignment)"
        except Exception as assign_error:
            current_app.logger.warning(f"Auto-assignment failed: {assign_error}")
            assignment_message = " (auto-assignment pending)"
        
        success_message = f'Work order {work_order.ticket_number} created successfully{assignment_message}!'
        
        if request.is_json:
            return jsonify({
                'message': success_message,
                'work_order_id': work_order.id,
                'ticket_number': work_order.ticket_number,
                'assigned_to': work_order.assigned_to,
                'status': work_order.status.value
            }), 201
        else:
            flash(success_message, 'success')
            return redirect(url_for('web.maintenance_work_orders'))
            
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Work order creation error: {str(e)}")
        error_message = f'Error creating work order: {str(e)}'
        
        if request.is_json:
            return jsonify({'error': error_message}), 500
        else:
            flash(error_message, 'error')
            return redirect(url_for('web.maintenance_work_orders_new'))

@bp.route('/maintenance/work-orders/<int:order_id>')
@require_auth(roles=[UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_work_order_detail(user, order_id):
    """Work order detail page"""
    try:
        work_order = WorkOrder.query.get_or_404(order_id)
        
        # Check if user has access to this work order
        if user.property_id != work_order.property_id:
            flash('Access denied to this work order', 'error')
            return redirect(url_for('web.maintenance_work_orders'))
        
        return render_template('maintenance/work_order_detail.html', 
                             user=user, 
                             work_order=work_order,
                             order_id=order_id)
    except Exception as e:
        current_app.logger.error(f"Error loading work order detail: {e}")
        flash('Work order not found', 'error')
        return redirect(url_for('web.maintenance_work_orders'))

@bp.route('/maintenance/inventory')
@require_auth(roles=[UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_inventory(user):
    """Maintenance inventory page"""
    return render_template('maintenance/inventory.html', user=user)

@bp.route('/maintenance/reports')
@require_auth(roles=[UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_reports(user):
    """Maintenance reports page - supervisor only"""
    return render_template('maintenance/reports.html', user=user)

@bp.route('/maintenance/staff')
@require_auth(roles=[UserRole.MAINTENANCE_SUPERVISOR])
def maintenance_staff(user):
    """Maintenance staff management page - supervisor only"""
    try:
        # Get maintenance staff for this property
        staff_members = User.query.filter_by(
            property_id=user.property_id,
            role=UserRole.MAINTENANCE_STAFF,
            is_active=True
        ).all()
        
        # Get workload data
        staff_workload = WorkOrderService.get_maintenance_staff_workload(user.property_id)
        
        return render_template('maintenance/staff.html', 
                             user=user, 
                             staff_members=staff_members,
                             staff_workload=staff_workload)
    except Exception as e:
        current_app.logger.error(f"Error loading staff page: {e}")
        flash('Error loading staff data', 'error')
        return render_template('maintenance/staff.html', user=user, staff_members=[], staff_workload=[])