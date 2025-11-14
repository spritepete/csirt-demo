# CIM Routes Module
from flask import render_template, request, jsonify, redirect, url_for
from datetime import datetime
from models import db, CIMCase, CIMCorrespondence, INCIncident
from email_sim import email_sim


def init_cim_routes(app):
    """Initialize CIM application routes"""
    
    @app.route('/cim')
    def cim_app():
        """CIM case management dashboard"""
        cases = CIMCase.query.order_by(CIMCase.created_at.desc()).all()
        
        # Calculate statistics
        stats = {
            'open_cases': CIMCase.query.filter(
                CIMCase.status.in_(['new', 'open', 'awaiting_analyst'])
            ).count(),
            'awaiting_response': CIMCase.query.filter_by(
                status='awaiting_reporter'
            ).count(),
            'this_month': CIMCase.query.filter(
                CIMCase.created_at >= datetime.utcnow().replace(day=1)
            ).count(),
            'total_cases': CIMCase.query.count()
        }
        
        return render_template('cim_app.html', cases=cases, stats=stats)
    
    
    @app.route('/cim/<cim_number>')
    def cim_case_detail(cim_number):
        """CIM case detail view with full timeline"""
        case = CIMCase.query.get_or_404(cim_number)
        correspondence = case.correspondence.order_by(
            CIMCorrespondence.timestamp.desc()
        ).all()
        
        # Get linked incident if exists
        incident = None
        if case.linked_inc:
            incident = INCIncident.query.get(case.linked_inc)
        
        return render_template('cim_detail.html', 
                             case=case, 
                             correspondence=correspondence,
                             incident=incident)
    
    
    @app.route('/api/cim/cases/<cim_number>/send-email', methods=['POST'])
    def cim_send_email(cim_number):
        """Send email to reporter"""
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        # Get next sequence number
        last_corr = case.correspondence.order_by(
            CIMCorrespondence.seq_id.desc()
        ).first()
        next_seq = (last_corr.seq_id + 1) if last_corr else 1
        
        # Generate message ID
        case_num = cim_number.split('-')[-1]
        message_id = f"<cim{case_num}-{next_seq:03d}@csirt.company.com>"
        
        # Simulate sending email
        email_sim.send_email(
            from_addr='csirt@company.com',
            to_addr=case.reporter_email,
            subject=f"Re: {case.subject} [CIM-{case_num}]",
            body=data.get('body', ''),
            message_id=message_id,
            in_reply_to=data.get('in_reply_to')
        )
        
        # Record correspondence
        corr = CIMCorrespondence(
            cim_number=cim_number,
            seq_id=next_seq,
            direction='outbound',
            from_address='csirt@company.com',
            to_address=case.reporter_email,
            subject=data.get('subject', f"Re: {case.subject}"),
            body=data.get('body', ''),
            message_id=message_id,
            inc_triggered=data.get('inc_triggered', False),
            triggered_by_inc=data.get('triggered_by_inc'),
            triggered_by_analyst=data.get('triggered_by_analyst', 'system')
        )
        db.session.add(corr)
        
        # Update case
        case.iteration_count += 1
        case.status = 'awaiting_reporter'
        case.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'seq_id': next_seq,
            'message_id': message_id
        })
    
    
    @app.route('/api/cim/cases/<cim_number>/update-status', methods=['POST'])
    def cim_update_status(cim_number):
        """Update case status"""
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        old_status = case.status
        case.status = data.get('status')
        case.updated_at = datetime.utcnow()
        
        if data.get('assigned_analyst'):
            case.assigned_analyst = data['assigned_analyst']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'old_status': old_status,
            'new_status': case.status
        })
    
    @app.route('/api/cim/cases/create', methods=['POST'])
    def cim_create_case():
        """Manually create a new CIM case"""
        data = request.json
        
        # Generate next CIM number
        import re
        latest = CIMCase.query.order_by(CIMCase.cim_number.desc()).first()
        if latest:
            num = int(re.search(r'-(\d+)$', latest.cim_number).group(1)) + 1
        else:
            num = 1
        
        cim_number = f"CIM-2025-{num:05d}"
        
        # Create case
        case = CIMCase(
            cim_number=cim_number,
            reporter_email=data['reporter_email'],
            reporter_name=data.get('reporter_name', ''),
            subject=data['subject'],
            initial_report=data.get('initial_report', ''),
            status='new',
            priority=data.get('priority', 'medium'),
            assigned_analyst=data.get('assigned_analyst'),
            assigned_to=data.get('assigned_to'),
            assignment_date=datetime.utcnow() if data.get('assigned_to') else None
        )
        db.session.add(case)
        
        # Add initial correspondence
        corr = CIMCorrespondence(
            cim_number=cim_number,
            seq_id=1,
            direction='inbound',
            from_address=data['reporter_email'],
            to_address='csirt@company.com',
            subject=data['subject'],
            body=data.get('initial_report', ''),
            message_id=f"<manual-{cim_number}@company.com>"
        )
        db.session.add(corr)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'redirect': f'/cim/{cim_number}'
        })
    
    @app.route('/api/cim/cases/<cim_number>/assign', methods=['POST'])
    def cim_assign_user(cim_number):
        """Assign or reassign a case to a user"""
        from models import User
        
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        username = data.get('username')
        
        # Validate user exists and is active
        if username:
            user = User.query.filter_by(username=username, active=True).first()
            if not user:
                return jsonify({'error': 'User not found or inactive'}), 404
        
        old_assignee = case.assigned_to
        case.assigned_to = username if username else None
        case.assignment_date = datetime.utcnow() if username else None
        case.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'old_assignee': old_assignee,
            'new_assignee': username,
            'assigned_user_name': user.full_name if username else None
        })
    
    @app.route('/api/cim/cases/<cim_number>/link-incident', methods=['POST'])
    def cim_link_incident(cim_number):
        """Link case to an incident"""
        from models import INCCIMLink, INCTimeline
        
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        inc_number = data.get('inc_number')
        incident = INCIncident.query.get(inc_number)
        
        if not incident:
            return jsonify({'error': 'Incident not found'}), 404
        
        # Create link
        link = INCCIMLink(
            inc_number=inc_number,
            cim_number=cim_number,
            linked_by=data.get('analyst', 'Manual'),
            link_reason=data.get('reason', 'Manually linked'),
            is_primary=False
        )
        db.session.add(link)
        
        # Update case
        case.linked_inc = inc_number
        case.status = 'escalated_to_inc'
        case.escalation_date = datetime.utcnow()
        
        # Add timeline entry to incident
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='cim_event',
            description=f'Case {cim_number} linked to incident',
            actor=data.get('analyst', 'Manual'),
            related_cim=cim_number,
            icon='🔗'
        )
        db.session.add(timeline)
        
        # Update incident count
        incident.linked_cim_count += 1
        
        db.session.commit()
        
        return jsonify({'success': True, 'inc_number': inc_number})
    
    @app.route('/api/cim/events/<int:event_id>/take', methods=['POST'])
    def cim_take_event(event_id):
        """Analyst takes ownership of an event/correspondence"""
        from models import User
        
        event = CIMCorrespondence.query.get_or_404(event_id)
        data = request.json
        
        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400
        
        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404
        
        # Update event assignment
        event.working_analyst = username
        event.working_analyst_name = user.full_name
        event.taken_at = datetime.utcnow()
        event.work_status = 'working'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'event_id': event_id,
            'working_analyst': username,
            'working_analyst_name': user.full_name,
            'taken_at': event.taken_at.isoformat()
        })
    
    @app.route('/api/cim/events/<int:event_id>/release', methods=['POST'])
    def cim_release_event(event_id):
        """Release ownership of an event/correspondence"""
        event = CIMCorrespondence.query.get_or_404(event_id)
        
        # Clear assignment
        event.working_analyst = None
        event.working_analyst_name = None
        event.taken_at = None
        event.work_status = 'unassigned'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'event_id': event_id,
            'work_status': 'unassigned'
        })
    
    @app.route('/api/cim/events/<int:event_id>/complete', methods=['POST'])
    def cim_complete_event(event_id):
        """Mark an event as completed"""
        event = CIMCorrespondence.query.get_or_404(event_id)
        
        event.work_status = 'completed'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'event_id': event_id,
            'work_status': 'completed'
        })
