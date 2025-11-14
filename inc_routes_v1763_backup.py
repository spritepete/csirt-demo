# INC Routes Module
from flask import render_template, request, jsonify
from datetime import datetime
from models import (db, INCIncident, INCTimeline, INCCIMLink, 
                    INCINVLink, CIMCase, INVInvestigation, CIMCorrespondence)


def transfer_inc_ownership(inc_number, modifier_username, modifier_name):
    """
    Transfer current ownership to the analyst who modified the incident.
    v1.7.6 feature for tracking incident ownership changes.
    
    Args:
        inc_number: INC incident number
        modifier_username: Username of the modifier
        modifier_name: Full name of the modifier
    
    Returns:
        bool: True if transfer successful, False otherwise
    """
    try:
        incident = INCIncident.query.get(inc_number)
        if not incident:
            return False
        
        # Only transfer if different from current owner
        if incident.current_owner != modifier_username:
            old_owner = incident.current_owner_name or "Unassigned"
            
            # Update current ownership
            incident.current_owner = modifier_username
            incident.current_owner_name = modifier_name
            incident.last_modified_by = modifier_username
            incident.last_modified_at = datetime.utcnow()
            
            # Add timeline entry for ownership change
            timeline = INCTimeline(
                inc_number=inc_number,
                entry_type='ownership_change',
                description=f'Ownership transferred from {old_owner} to {modifier_name}',
                actor=modifier_username,
                icon='👤'
            )
            db.session.add(timeline)
            
            db.session.commit()
            return True
        
        # Same owner, just update last_modified timestamp
        incident.last_modified_by = modifier_username
        incident.last_modified_at = datetime.utcnow()
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"Error transferring ownership: {e}")
        return False


def serialize_incident(incident, include_links=False):
    """
    Serialize INCIncident model to JSON-compatible dict.
    v1.7.6: Includes owner and status fields.
    
    Args:
        incident: INCIncident model instance
        include_links: Whether to include linked CIM/INV data
    
    Returns:
        dict: Serialized incident data
    """
    data = {
        'inc_number': incident.inc_number,
        'incident_type': incident.incident_type,
        'title': incident.title,
        'description': incident.description,
        'severity': incident.severity,
        'priority': incident.priority,
        'status': incident.status,
        'incident_commander': incident.incident_commander,
        'assigned_to': incident.assigned_to,
        'assignment_date': incident.assignment_date.isoformat() if incident.assignment_date else None,
        'created_at': incident.created_at.isoformat() if incident.created_at else None,
        'updated_at': incident.updated_at.isoformat() if incident.updated_at else None,
        # v1.7.6: Owner fields
        'owner': incident.owner,
        'owner_name': incident.owner_name,
        'created_by': incident.created_by,
        'created_at_timestamp': incident.created_at_timestamp.isoformat() if incident.created_at_timestamp else None,
        # v1.7.6: Current owner fields
        'current_owner': incident.current_owner,
        'current_owner_name': incident.current_owner_name,
        'last_modified_by': incident.last_modified_by,
        'last_modified_at': incident.last_modified_at.isoformat() if incident.last_modified_at else None,
        # v1.7.6: Simple status
        'simple_status': incident.simple_status,
        # Counts
        'linked_cim_count': incident.linked_cim_count,
        'linked_inv_count': incident.linked_inv_count
    }
    
    if include_links:
        # Add linked items
        data['linked_cases'] = [
            link.cim_number for link in 
            incident.cim_links.filter_by(link_status='active').all()
        ]
        data['linked_actions'] = [
            link.inv_number for link in incident.inv_links.all()
        ]
    
    return data


def init_inc_routes(app):
    """Initialize INC application routes"""
    
    @app.route('/inc')
    def inc_app():
        """INC incident management dashboard"""
        incidents = INCIncident.query.order_by(
            INCIncident.created_at.desc()
        ).all()
        
        # Get linked items for each incident
        for inc in incidents:
            inc.linked_cases = [
                link.cim_number for link in 
                inc.cim_links.filter_by(link_status='active').all()
            ]
            inc.linked_actions = [
                link.inv_number for link in inc.inv_links.all()
            ]
        
        return render_template('inc_app.html', incidents=incidents)
    
    
    @app.route('/inc/<inc_number>')
    def inc_detail(inc_number):
        """INC incident detail view with unified timeline"""
        incident = INCIncident.query.get_or_404(inc_number)
        
        # Get linked CIM cases
        cim_links = incident.cim_links.filter_by(link_status='active').all()
        linked_cases = []
        for link in cim_links:
            case = CIMCase.query.get(link.cim_number)
            if case:
                linked_cases.append(case)
        
        # Get linked INV actions
        inv_links = incident.inv_links.all()
        linked_actions = []
        for link in inv_links:
            action = INVInvestigation.query.get(link.inv_number)
            if action:
                linked_actions.append(action)
        
        # Get timeline (limit to last 50 entries)
        timeline_entries = incident.timeline.order_by(
            INCTimeline.timestamp.desc()
        ).limit(50).all()
        
        return render_template('inc_detail.html',
                             incident=incident,
                             linked_cases=linked_cases,
                             linked_actions=linked_actions,
                             timeline=timeline_entries)
    
    @app.route('/api/inc/<inc_number>/link-cim', methods=['POST'])
    def inc_link_cim(inc_number):
        """Link a CIM case to incident"""
        from flask import session
        from models import User
        
        incident = INCIncident.query.get_or_404(inc_number)
        data = request.json
        
        cim_number = data.get('cim_number')
        case = CIMCase.query.get(cim_number)
        
        if not case:
            return jsonify({'error': 'CIM case not found'}), 404
        
        # Get current user for ownership tracking
        current_username = session.get('username')
        analyst_name = data.get('analyst', 'system')
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
            if current_user:
                analyst_name = current_user.full_name
        
        # Create link
        link = INCCIMLink(
            inc_number=inc_number,
            cim_number=cim_number,
            linked_by=analyst_name,
            link_reason=data.get('reason', ''),
            is_primary=data.get('is_primary', False)
        )
        db.session.add(link)
        
        # Update case
        case.linked_inc = inc_number
        case.status = 'escalated_to_inc'
        case.escalation_date = datetime.utcnow()
        
        # Add timeline entry
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='cim_event',
            description=f'Case {cim_number} linked to incident',
            actor=analyst_name,
            related_cim=cim_number,
            icon='🔗'
        )
        db.session.add(timeline)
        
        # Update incident count
        incident.linked_cim_count += 1
        
        db.session.commit()
        
        # v1.7.6: Transfer ownership after modification
        if current_username:
            transfer_inc_ownership(inc_number, current_username, analyst_name)
        
        return jsonify({'success': True, 'cim_number': cim_number})
    
    
    @app.route('/api/inc/<inc_number>/bulk-action', methods=['POST'])
    def inc_bulk_action(inc_number):
        """Trigger bulk action on all linked CIM cases"""
        from flask import session
        from models import User
        
        incident = INCIncident.query.get_or_404(inc_number)
        data = request.json
        
        action_type = data.get('action_type')
        
        # Get current user for ownership tracking
        current_username = session.get('username')
        analyst_name = data.get('analyst', 'system')
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
            if current_user:
                analyst_name = current_user.full_name
        
        # Get all active linked cases
        links = incident.cim_links.filter_by(link_status='active').all()
        results = []
        
        for link in links:
            case = CIMCase.query.get(link.cim_number)
            if case:
                results.append({
                    'cim_number': case.cim_number,
                    'status': 'processed'
                })
        
        # Add timeline entry
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='inc_action',
            description=f'Bulk action: {action_type} on {len(results)} cases',
            actor=analyst_name,
            icon='⚡'
        )
        db.session.add(timeline)
        
        db.session.commit()
        
        # v1.7.6: Transfer ownership after modification
        if current_username:
            transfer_inc_ownership(inc_number, current_username, analyst_name)
        
        return jsonify({
            'success': True,
            'action_type': action_type,
            'cases_affected': len(results),
            'results': results
        })
    
    @app.route('/api/inc/create', methods=['POST'])
    def inc_create_incident():
        """Create a new incident"""
        from flask import session
        from models import User
        
        data = request.json
        
        # Generate next INC number
        import re
        latest = INCIncident.query.order_by(INCIncident.inc_number.desc()).first()
        if latest:
            num = int(re.search(r'-(\d+)$', latest.inc_number).group(1)) + 1
        else:
            num = 1
        
        inc_number = f"INC-2025-{num:04d}"
        
        # Get current logged-in user for auto-assignment
        current_username = session.get('username')
        current_user = None
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
        
        # If escalating from CIM and no assignment specified, assign to current user
        assigned_to = data.get('assigned_to')
        incident_commander = data.get('incident_commander', 'Manual')
        
        if data.get('cim_number') and current_user:
            # Auto-assign incident to the user who is escalating from CIM
            if not assigned_to:
                assigned_to = current_user.username
            if incident_commander == 'Manual':
                incident_commander = current_user.full_name
        
        # Create incident
        incident = INCIncident(
            inc_number=inc_number,
            incident_type=data.get('incident_type', 'general'),
            title=data['title'],
            description=data.get('description', ''),
            severity=data.get('severity', 'medium'),
            priority=data.get('priority', 'p3'),
            status='new',
            incident_commander=incident_commander,
            assigned_to=assigned_to,
            assignment_date=datetime.utcnow() if assigned_to else None,
            # v1.7.6: Owner tracking (immutable - first creator)
            owner=current_user.username if current_user else None,
            owner_name=current_user.full_name if current_user else 'Manual',
            created_by=current_user.username if current_user else None,
            created_at_timestamp=datetime.utcnow(),
            # v1.7.6: Current owner (mutable - tracks last modifier)
            current_owner=current_user.username if current_user else None,
            current_owner_name=current_user.full_name if current_user else 'Manual',
            last_modified_by=current_user.username if current_user else None,
            last_modified_at=datetime.utcnow(),
            # v1.7.6: Simplified status (open by default)
            simple_status='open'
        )
        db.session.add(incident)
        
        # If cim_number provided, link it
        if data.get('cim_number'):
            link = INCCIMLink(
                inc_number=inc_number,
                cim_number=data['cim_number'],
                linked_by=current_user.full_name if current_user else 'Manual',
                link_reason='Initial case for new incident',
                is_primary=True
            )
            db.session.add(link)
            
            case = CIMCase.query.get(data['cim_number'])
            if case:
                case.linked_inc = inc_number
                case.status = 'escalated_to_inc'
                case.escalation_date = datetime.utcnow()
            
            incident.linked_cim_count = 1
        
        # Add creation timeline entry
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='inc_action',
            description=f'Incident created',
            actor=incident_commander,
            icon='🎯'
        )
        db.session.add(timeline)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'inc_number': inc_number,
            'redirect': f'/inc/{inc_number}'
        })
    
    @app.route('/api/inc/list', methods=['GET'])
    def inc_list_incidents():
        """Get list of incidents with v1.7.6 owner and status fields"""
        incidents = INCIncident.query.filter(
            INCIncident.status.in_(['new', 'active', 'in_progress'])
        ).order_by(INCIncident.created_at.desc()).all()
        
        return jsonify({
            'incidents': [serialize_incident(inc, include_links=True) for inc in incidents]
        })
    
    
    @app.route('/api/inc/<inc_number>/create-inv', methods=['POST'])
    def inc_create_inv(inc_number):
        """Create new INV investigation from incident (v1.1 feature)"""
        from flask import session
        from models import User
        
        incident = INCIncident.query.get_or_404(inc_number)
        data = request.json
        
        # Generate next INV number
        import re
        latest = INVInvestigation.query.order_by(INVInvestigation.inv_number.desc()).first()
        if latest:
            num = int(re.search(r'-(\d+)$', latest.inv_number).group(1)) + 1
        else:
            num = 1
        
        inv_number = f"INV-2025-{num:05d}"
        
        # Extract IOCs from incident if available
        iocs = incident.iocs_json or {}
        target_asset = data.get('target_asset', '')
        if not target_asset and iocs:
            # Use first available IOC as target
            if iocs.get('domains'):
                target_asset = iocs['domains'][0]
            elif iocs.get('ips'):
                target_asset = iocs['ips'][0]
        
        # Get current logged-in user for auto-assignment
        current_username = session.get('username')
        current_user = None
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
        
        # Auto-assign to current user if no assignment specified
        assigned_to = data.get('assigned_to')
        if not assigned_to and current_user:
            assigned_to = current_user.username
        
        # Create investigation
        investigation = INVInvestigation(
            inv_number=inv_number,
            action_type=data.get('action_type', 'abuse_report_takedown'),
            title=data.get('title', f"Takedown action for {inc_number}"),
            description=data.get('description', f"Investigation triggered from {inc_number}"),
            priority=data.get('priority', incident.priority),
            status='draft',
            target_asset=target_asset,
            target_asset_type=data.get('target_asset_type', 'domain'),
            provider_name=data.get('provider_name', 'TBD'),
            provider_contact=data.get('provider_contact', 'abuse@provider.com'),
            primary_incident=inc_number,
            linked_incidents=[inc_number],
            assigned_to=assigned_to,
            assignment_date=datetime.utcnow() if assigned_to else None
        )
        db.session.add(investigation)
        
        # Create INC-INV link
        link = INCINVLink(
            inc_number=inc_number,
            inv_number=inv_number,
            linked_by=current_user.full_name if current_user else data.get('analyst', 'system'),
            is_primary=True
        )
        db.session.add(link)
        
        # Update incident count
        incident.linked_inv_count += 1
        
        # Add timeline entry to INC
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='inv_event',
            description=f'Investigation {inv_number} created',
            actor=current_user.full_name if current_user else data.get('analyst', 'system'),
            related_inv=inv_number,
            icon='🎯'
        )
        db.session.add(timeline)
        
        db.session.commit()
        
        # v1.7.6: Transfer ownership after modification
        if current_username:
            transfer_inc_ownership(inc_number, current_username, current_user.full_name)
        
        return jsonify({
            'success': True,
            'inv_number': inv_number,
            'redirect': f'/inv/{inv_number}'
        })

    
    @app.route('/api/inc/<inc_number>/prepare-bulk-reply', methods=['GET'])
    def inc_prepare_bulk_reply(inc_number):
        """Get linked CIM cases for bulk reply selection (v1.1 feature)"""
        incident = INCIncident.query.get_or_404(inc_number)
        
        # Get all active linked cases
        links = incident.cim_links.filter_by(link_status='active').all()
        cases_data = []
        
        for link in links:
            case = CIMCase.query.get(link.cim_number)
            if case and case.status not in ['closed', 'resolved']:
                cases_data.append({
                    'cim_number': case.cim_number,
                    'reporter_email': case.reporter_email,
                    'reporter_name': case.reporter_name,
                    'subject': case.subject,
                    'status': case.status,
                    'priority': case.priority,
                    'iteration_count': case.iteration_count,
                    'created_at': case.created_at.strftime('%Y-%m-%d %H:%M')
                })
        
        return jsonify({
            'success': True,
            'inc_number': inc_number,
            'cases': cases_data,
            'total_cases': len(cases_data)
        })
    
    
    @app.route('/api/inc/<inc_number>/execute-bulk-reply', methods=['POST'])
    def inc_execute_bulk_reply(inc_number):
        """Execute bulk reply to selected CIM cases (v1.1 feature)"""
        from email_sim import email_sim
        import uuid
        from flask import session
        from models import User
        
        incident = INCIncident.query.get_or_404(inc_number)
        data = request.json
        
        selected_cases = data.get('selected_cases', [])
        message_body = data.get('message_body', '')
        message_subject = data.get('message_subject', 'Update from CSIRT Team')
        analyst = data.get('analyst', 'system')
        
        if not selected_cases:
            return jsonify({'error': 'No cases selected'}), 400
        
        # Generate unique bulk reply ID
        bulk_reply_id = f"BULK-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
        
        # Process each selected case
        results = []
        success_count = 0
        
        for cim_number in selected_cases:
            case = CIMCase.query.get(cim_number)
            if not case:
                results.append({
                    'cim_number': cim_number,
                    'status': 'error',
                    'message': 'Case not found'
                })
                continue
            
            try:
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
                    body=message_body,
                    message_id=message_id
                )
                
                # Record correspondence with bulk reply metadata
                corr = CIMCorrespondence(
                    cim_number=cim_number,
                    seq_id=next_seq,
                    direction='outbound',
                    from_address='csirt@company.com',
                    to_address=case.reporter_email,
                    subject=message_subject,
                    body=message_body,
                    message_id=message_id,
                    inc_triggered=True,
                    triggered_by_inc=inc_number,
                    triggered_by_analyst=analyst,
                    is_bulk_reply=True,
                    bulk_reply_id=bulk_reply_id
                )
                db.session.add(corr)
                
                # Update case status
                case.iteration_count += 1
                case.status = 'awaiting_reporter'
                case.updated_at = datetime.utcnow()
                
                success_count += 1
                results.append({
                    'cim_number': cim_number,
                    'status': 'success',
                    'message': f'Reply sent (seq: {next_seq})'
                })
                
            except Exception as e:
                results.append({
                    'cim_number': cim_number,
                    'status': 'error',
                    'message': str(e)
                })
        
        # Add timeline entry to INC
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='inc_action',
            description=f'Bulk reply sent to {success_count} cases',
            actor=analyst,
            icon='📧',
            bulk_action_type='bulk_reply',
            bulk_reply_id=bulk_reply_id,
            affected_cases_count=success_count
        )
        db.session.add(timeline)
        
        db.session.commit()
        
        # v1.7.6: Transfer ownership after modification
        current_username = session.get('username')
        current_user = None
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
            if current_user:
                transfer_inc_ownership(inc_number, current_username, current_user.full_name)
        
        return jsonify({
            'success': True,
            'bulk_reply_id': bulk_reply_id,
            'total_selected': len(selected_cases),
            'success_count': success_count,
            'results': results
        })
    
    @app.route('/api/inc/<inc_number>/assign', methods=['POST'])
    def inc_assign_user(inc_number):
        """Assign or reassign an incident to a user"""
        from flask import session
        from models import User
        
        incident = INCIncident.query.get_or_404(inc_number)
        data = request.json
        
        username = data.get('username')
        
        # Get current user performing the assignment
        current_username = session.get('username')
        current_user = None
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
        
        # Validate user exists and is active
        if username:
            user = User.query.filter_by(username=username, active=True).first()
            if not user:
                return jsonify({'error': 'User not found or inactive'}), 404
        
        old_assignee = incident.assigned_to
        incident.assigned_to = username if username else None
        incident.assignment_date = datetime.utcnow() if username else None
        incident.updated_at = datetime.utcnow()
        
        # Add timeline entry
        if username:
            timeline = INCTimeline(
                inc_number=inc_number,
                entry_type='inc_action',
                description=f'Incident assigned to {user.full_name}',
                actor=data.get('actor', current_user.full_name if current_user else 'system'),
                icon='👤'
            )
        else:
            timeline = INCTimeline(
                inc_number=inc_number,
                entry_type='inc_action',
                description='Incident unassigned',
                actor=data.get('actor', current_user.full_name if current_user else 'system'),
                icon='👤'
            )
        db.session.add(timeline)
        
        db.session.commit()
        
        # v1.7.6: Transfer ownership after modification
        if current_username and current_user:
            transfer_inc_ownership(inc_number, current_username, current_user.full_name)
        
        return jsonify({
            'success': True,
            'inc_number': inc_number,
            'old_assignee': old_assignee,
            'new_assignee': username,
            'assigned_user_name': user.full_name if username else None
        })
    
    @app.route('/api/inc/<inc_number>/status', methods=['PUT'])
    def inc_update_status(inc_number):
        """
        Update incident simple_status (v1.7.6 feature)
        Maps detailed status to simple_status: 'open' or 'resolved'
        """
        from flask import session
        from models import User
        
        incident = INCIncident.query.get_or_404(inc_number)
        data = request.json
        
        new_status = data.get('status')  # detailed status
        simple_status = data.get('simple_status')  # optional override
        
        # Get current user
        current_username = session.get('username')
        current_user = None
        if current_username:
            current_user = User.query.filter_by(username=current_username, active=True).first()
        
        # Map detailed status to simple_status if not explicitly provided
        if not simple_status:
            if new_status in ['resolved', 'closed', 'archived']:
                simple_status = 'resolved'
            else:
                simple_status = 'open'
        
        old_status = incident.status
        old_simple_status = incident.simple_status
        
        # Update status fields
        if new_status:
            incident.status = new_status
        incident.simple_status = simple_status
        incident.updated_at = datetime.utcnow()
        
        # Add timeline entry
        actor = current_user.full_name if current_user else data.get('actor', 'system')
        timeline = INCTimeline(
            inc_number=inc_number,
            entry_type='status_change',
            description=f'Status changed from {old_status} to {new_status or "unchanged"} (simple: {old_simple_status} → {simple_status})',
            actor=actor,
            icon='🔄'
        )
        db.session.add(timeline)
        
        db.session.commit()
        
        # v1.7.6: Transfer ownership after modification
        if current_username and current_user:
            transfer_inc_ownership(inc_number, current_username, current_user.full_name)
        
        return jsonify({
            'success': True,
            'inc_number': inc_number,
            'old_status': old_status,
            'new_status': incident.status,
            'old_simple_status': old_simple_status,
            'new_simple_status': incident.simple_status
        })
