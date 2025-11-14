# CIM Routes Module
import re
from flask import render_template, request, jsonify, redirect, url_for, session
from datetime import datetime
from uuid import uuid4
from models import (
    db,
    CIMCase,
    CIMCorrespondence,
    CIMStateHistory,
    INCIncident,
    INCCIMLink,
    INCTimeline,
    CIMBulkOperation,
    CIMBulkOperationCase,
    User,
)
from email_sim import email_sim
from state_manager import get_available_transitions


def init_cim_routes(app):
    """Initialize CIM application routes"""
    MAX_BULK_SELECTION = 50

    def _generate_bulk_id():
        return f"cim-bulk-{uuid4().hex[:12]}"

    def _create_bulk_operation(operation_type, username, case_numbers):
        bulk_op = CIMBulkOperation(
            bulk_id=_generate_bulk_id(),
            operation_type=operation_type,
            initiated_by=username,
            case_count=len(case_numbers),
            status='pending'
        )
        db.session.add(bulk_op)
        db.session.flush()  # Ensure bulk_op.id available for child rows
        return bulk_op

    def _normalize_case_numbers(case_numbers):
        if not isinstance(case_numbers, list):
            return []

        normalised = []
        seen = set()
        for raw_number in case_numbers:
            if not isinstance(raw_number, str):
                continue
            cleaned = raw_number.strip().upper()
            if not cleaned or cleaned in seen:
                continue
            seen.add(cleaned)
            normalised.append(cleaned)
        return normalised

    def _build_bulk_operation_payload(bulk_op):
        metadata = dict(bulk_op.result_json or {})
        counts = {
            'requested': metadata.pop('requested', bulk_op.case_count),
            'success': metadata.pop('success', 0),
            'failed': metadata.pop('failed', 0),
            'skipped': metadata.pop('skipped', 0)
        }

        initiator = bulk_op.initiator

        results = [
            {
                'cim_number': entry.cim_number,
                'outcome': entry.outcome,
                'message': entry.message,
                'metadata': entry.metadata_json,
                'updated_at': entry.updated_at.isoformat() if entry.updated_at else None
            }
            for entry in bulk_op.case_results.order_by(CIMBulkOperationCase.id.asc()).all()
        ]

        return {
            'bulk_id': bulk_op.bulk_id,
            'operation': bulk_op.operation_type,
            'status': bulk_op.status,
            'summary': bulk_op.summary,
            'initiated_by': {
                'username': bulk_op.initiated_by,
                'full_name': initiator.full_name if initiator else None
            },
            'case_count': bulk_op.case_count,
            'created_at': bulk_op.created_at.isoformat() if bulk_op.created_at else None,
            'counts': counts,
            'metadata': metadata,
            'results': results
        }

    def _generate_inc_number():
        latest_incident = INCIncident.query.order_by(INCIncident.inc_number.desc()).first()
        if latest_incident:
            match = re.search(r'-(\d+)$', latest_incident.inc_number)
            if match:
                sequence = int(match.group(1)) + 1
            else:
                sequence = 1
        else:
            sequence = 1
        return f"INC-2025-{sequence:04d}"

    def _record_bulk_case_result(bulk_operation, cim_number, outcome, message, metadata=None):
        result = CIMBulkOperationCase(
            bulk_operation_id=bulk_operation.id,
            cim_number=cim_number,
            outcome=outcome,
            message=message,
            metadata_json=metadata
        )
        db.session.add(result)
        return result

    def _finalize_bulk_operation(bulk_operation, success_count, failure_count, skipped_count):
        if failure_count == 0 and success_count > 0:
            status = 'completed'
        elif success_count == 0 and failure_count > 0:
            status = 'failed'
        elif success_count == 0 and failure_count == 0:
            status = 'completed'
        else:
            status = 'partial'

        bulk_operation.status = status
        bulk_operation.summary = (
            f"{success_count} success, {failure_count} failed, {skipped_count} skipped"
        )
        bulk_operation.result_json = {
            'requested': bulk_operation.case_count,
            'success': success_count,
            'failed': failure_count,
            'skipped': skipped_count
        }
        return status

    def _get_cim_statistics():
        """Helper function to calculate CIM case statistics
        
        Returns:
            dict: Statistics with keys:
                - open_cases: Count of new/open/awaiting_analyst cases
                - awaiting_response: Count of cases awaiting_reporter
                - this_month: Count of cases created this month
                - total_cases: Total count of all cases
        """
        return {
            'open_cases': CIMCase.query.filter(
                CIMCase.status.in_(['new', 'open'])
            ).count(),
            # v1.7.6.4: Look for substatus='awaiting_reporter', not status
            'awaiting_response': CIMCase.query.filter(
                CIMCase.status == 'open',
                CIMCase.substatus == 'awaiting_reporter'
            ).count(),
            'this_month': CIMCase.query.filter(
                CIMCase.created_at >= datetime.utcnow().replace(day=1)
            ).count(),
            'total_cases': CIMCase.query.count()
        }

    @app.route('/api/cim/statistics', methods=['GET'])
    def get_cim_statistics():
        """API endpoint to get current CIM case statistics
        
        Returns:
            JSON response with statistics:
            {
                "open_cases": int,
                "awaiting_response": int,
                "this_month": int,
                "total_cases": int
            }
        """
        try:
            stats = _get_cim_statistics()
            return jsonify(stats)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/cim')
    def cim_app():
        """CIM case management dashboard"""
        # Support hide_taken filter (v1.4)
        hide_taken = request.args.get('hide_taken', 'false').lower() == 'true'
        
        # Build query
        query = CIMCase.query
        if hide_taken:
            # Show only cases with no owner (assigned_to is NULL)
            query = query.filter(CIMCase.assigned_to == None)
        
        cases = query.order_by(CIMCase.created_at.desc()).all()
        
        # Get statistics from helper function
        stats = _get_cim_statistics()
        
        # v1.4: Add filter-aware counts
        stats['showing_count'] = len(cases)
        stats['hide_taken'] = hide_taken
        
        return render_template('cim_app.html', cases=cases, stats=stats)
    
    
    @app.route('/cim/<cim_number>')
    def cim_case_detail(cim_number):
        """CIM case detail view with full timeline (v1.7.8: includes state history)"""
        case = CIMCase.query.get_or_404(cim_number)
        correspondence = case.correspondence.order_by(
            CIMCorrespondence.timestamp.desc()
        ).all()
        
        # Get linked incident if exists
        incident = None
        if case.linked_inc:
            incident = INCIncident.query.get(case.linked_inc)
        
        # v1.7.8: Get state history ordered by most recent first
        state_history = CIMStateHistory.query.filter_by(
            cim_number=cim_number
        ).order_by(CIMStateHistory.changed_at.desc()).all()
        
        # v1.7.8.1: Get available state transitions for UI
        state_flow = get_available_transitions(case.cim_number)
        
        return render_template('cim_detail.html', 
                             case=case, 
                             correspondence=correspondence,
                             incident=incident,
                             state_history=state_history,
                             state_flow=state_flow)
    
    
    @app.route('/api/cim/cases/<cim_number>/send-email', methods=['POST'])
    def cim_send_email(cim_number):
        """Send email to reporter (v1.7.5: Auto-substatus to awaiting_reporter)"""
        from state_manager import send_email_to_reporter
        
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
        # v1.7.6.4: Get current analyst from session
        from flask import session as flask_session
        analyst = flask_session.get('username', 'system')
        
        # Get user for name
        analyst_name = 'System'
        if analyst != 'system':
            user = User.query.filter_by(username=analyst, active=True).first()
            if user:
                analyst_name = user.full_name
        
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
            triggered_by_analyst=data.get('triggered_by_analyst', analyst_name),
            # v1.7.6.7: Set correspondence working analyst
            working_analyst=analyst if analyst != 'system' else None,
            working_analyst_name=analyst_name if analyst != 'system' else None,
            taken_at=datetime.utcnow() if analyst != 'system' else None,
            work_status='working' if analyst != 'system' else 'unassigned'
        )
        db.session.add(corr)
        
        # Update case iteration count
        case.iteration_count += 1
        
        # v1.7.6.4: Fix substatus handling - keep status='open', set substatus='awaiting_reporter'
        
        # v1.7.6.7: Auto-assign case to analyst sending reply if unassigned
        if not case.assigned_to and analyst != 'system':
            user = User.query.filter_by(username=analyst, active=True).first()
            if user:
                case.assigned_to = analyst
                case.owner_name = user.full_name
                case.assigned_analyst = analyst  # Legacy field
                case.assignment_date = datetime.utcnow()
        
        if case.status == 'new':
            case.status = 'open'
            case.status_changed_at = datetime.utcnow()
            case.status_changed_by = analyst
        
        case.substatus = 'awaiting_reporter'
        case.substatus_changed_at = datetime.utcnow()
        case.updated_at = datetime.utcnow()

        # v1.7.5: Send email notification  
        if case.status == 'open':
            send_email_to_reporter(cim_number, analyst)

        db.session.commit()

        return jsonify({

            'success': True,
            'cim_number': cim_number,
            'seq_id': next_seq,
            'message_id': message_id,
            'status': case.status,
            'substatus': case.substatus
        })
    
    @app.route('/api/cim/cases/<cim_number>/receive-email', methods=['POST'])
    def cim_receive_email(cim_number):
        """Simulate receiving email from reporter (v1.7.5: Auto-substatus + Auto-reopen)"""
        from state_manager import receive_email_from_reporter
        
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        # Get next sequence number
        last_corr = case.correspondence.order_by(
            CIMCorrespondence.seq_id.desc()
        ).first()
        next_seq = (last_corr.seq_id + 1) if last_corr else 1
        
        # Generate message ID
        case_num = cim_number.split('-')[-1]
        message_id = f"<reporter-reply-{case_num}-{next_seq:03d}@reporter.com>"
        
        # Record inbound correspondence
        corr = CIMCorrespondence(
            cim_number=cim_number,
            seq_id=next_seq,
            direction='inbound',
            from_address=case.reporter_email,
            to_address='csirt@company.com',
            subject=data.get('subject', f"Re: {case.subject}"),
            body=data.get('body', ''),
            message_id=message_id,
            in_reply_to=data.get('in_reply_to')
        )
        db.session.add(corr)
        
        # Update case iteration count
        case.iteration_count += 1
        case.updated_at = datetime.utcnow()
        
        # v1.7.6.4: Don't set status here - let receive_email_from_reporter handle it
        # v1.7.5: Use state_manager to handle auto-reopen and substatus change
        success, result = receive_email_from_reporter(cim_number)
        
        if not success:
            db.session.rollback()
            return jsonify({'error': result}), 400
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'seq_id': next_seq,
            'message_id': message_id,
            'status': case.status,
            'substatus': case.substatus,
            'auto_reopened': case.status == 'open' and result.status == 'open'
        })
    
    
    @app.route('/api/cim/cases/<cim_number>/update-status', methods=['POST'])
    def cim_update_status(cim_number):
        """
        Update case status with full tracking (v1.7.8 upgrade)
        
        Provides same quality as auto-close: state history, correspondence,
        proper timestamps, and substatus management.
        
        Request body:
            {
                "status": "resolved" | "open" | "closed",
                "assigned_analyst": "username" (optional)
            }
        """
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        # Get current user from session
        current_username = session.get('username', 'system')
        current_user = User.query.filter_by(username=current_username, active=True).first()
        actor_name = current_user.full_name if current_user else current_username
        
        # Capture old state
        old_status = case.status
        old_substatus = case.substatus
        new_status = data.get('status')
        
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        
        # Skip if no change
        if old_status == new_status:
            return jsonify({
                'success': True,
                'no_change': True,
                'cim_number': cim_number,
                'status': new_status
            })
        
        now = datetime.utcnow()
        
        try:
            # Update case status fields
            case.status = new_status
            case.status_changed_at = now
            case.status_changed_by = current_username
            case.updated_at = now
            
            # Clear substatus when resolving/closing
            if new_status in ['resolved', 'closed']:
                case.substatus = None
            
            # Handle optional analyst assignment
            if data.get('assigned_analyst'):
                case.assigned_analyst = data['assigned_analyst']
            
            # v1.7.8.1: Mark ALL non-completed correspondence as completed when resolving/closing
            completed_events_count = 0
            if new_status in ['resolved', 'closed']:
                # Get all events that are NOT already completed (unassigned or working)
                pending_events = CIMCorrespondence.query.filter(
                    CIMCorrespondence.cim_number == cim_number,
                    CIMCorrespondence.work_status != 'completed'
                ).all()
                
                for event in pending_events:
                    event.work_status = 'completed'
                    event.working_analyst = current_username
                    event.working_analyst_name = actor_name
                    completed_events_count += 1
                
                if completed_events_count > 0:
                    print(f"[v1.7.8.1] Auto-completed {completed_events_count} non-completed events for {cim_number}")
            
            # Create state history record
            history = CIMStateHistory(
                cim_number=cim_number,
                previous_state=old_status,
                new_state=new_status,
                previous_substatus=old_substatus,
                new_substatus=case.substatus,
                changed_by=current_username,
                changed_at=now,
                transition_type='manual',
                trigger='manual_status_button',
                reason_comment=f'Manual status change by {actor_name} via detail page'
            )
            db.session.add(history)
            
            # Add correspondence entry
            last_corr = case.correspondence.order_by(
                CIMCorrespondence.seq_id.desc()
            ).first()
            next_seq = (last_corr.seq_id + 1) if last_corr else 1
            
            status_label = {
                'resolved': 'resolved',
                'open': 'reopened',
                'closed': 'closed'
            }.get(new_status, new_status)
            
            note_subject = f'Case {status_label} manually'
            note_body = f'{actor_name} manually changed case status from {old_status} to {new_status}.'
            
            # Add info about auto-completed events
            if completed_events_count > 0:
                note_body += f' {completed_events_count} event(s) automatically marked as completed.'
            
            correspondence = CIMCorrespondence(
                cim_number=cim_number,
                seq_id=next_seq,
                direction='internal',
                from_address=f'{current_username}@csirt.local',
                to_address=None,
                subject=note_subject,
                body=note_body,
                timestamp=now,
                inc_triggered=False,
                work_status='completed',
                working_analyst=current_username,
                working_analyst_name=actor_name
            )
            db.session.add(correspondence)
            
            db.session.commit()
            
            print(f"[v1.7.8] Manual status change: {cim_number} {old_status} → {new_status} by {actor_name}")
            if completed_events_count > 0:
                print(f"[v1.7.8.1] Auto-completed {completed_events_count} pending events")
            
            response = {
                'success': True,
                'cim_number': cim_number,
                'old_status': old_status,
                'new_status': new_status,
                'old_substatus': old_substatus,
                'new_substatus': case.substatus,
                'changed_by': actor_name,
                'changed_at': now.isoformat()
            }
            
            # Add auto-completed events info if any
            if completed_events_count > 0:
                response['auto_completed_events'] = completed_events_count
            
            return jsonify(response)
            
        except Exception as e:
            db.session.rollback()
            print(f"[v1.7.8] Error updating status for {cim_number}: {e}")
            return jsonify({
                'error': f'Failed to update status: {str(e)}'
            }), 500
    
    @app.route('/api/cim/cases/<cim_number>/change-substatus', methods=['POST'])
    def cim_change_substatus(cim_number):
        """Change case substatus manually (v1.7.5)
        
        This endpoint allows manual substatus changes for OPEN cases.
        It validates the substatus value and creates history records.
        
        Request body:
            {
                "substatus": "in_progress" | "awaiting_reporter" | "awaiting_analyst"
            }
        
        Returns:
            {
                "success": true,
                "cim_number": "CIM-2025-12345",
                "old_substatus": "awaiting_analyst",
                "new_substatus": "in_progress",
                "state": "open"
            }
        """
        from state_manager import change_case_state
        from flask import session
        
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        new_substatus = data.get('substatus')
        
        # Validate substatus
        valid_substatuses = ['in_progress', 'awaiting_reporter', 'awaiting_analyst']
        if new_substatus not in valid_substatuses:
            return jsonify({
                'error': f'Invalid substatus. Must be one of: {", ".join(valid_substatuses)}'
            }), 400
        
        # Only allow manual substatus changes for OPEN cases
        if case.status != 'open':
            return jsonify({
                'error': f'Cannot change substatus for cases in {case.status} state. Only OPEN cases can have substatus changed.'
            }), 400
        
        # Get current user from session
        changed_by = session.get('username', 'unknown')
        
        # Save old substatus for response
        old_substatus = case.substatus
        
        # Use state_manager to change substatus (this creates history record)
        success, result = change_case_state(
            cim_number=cim_number,
            new_state=None,  # Keep current state
            new_substatus=new_substatus,
            changed_by=changed_by,
            transition_type='manual',
            trigger='manual_substatus_button',
            reason_comment=f'Manual substatus change via detail page'
        )
        
        if not success:
            return jsonify({'error': result}), 400
        
        case = result
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'old_substatus': old_substatus,
            'new_substatus': case.substatus,
            'state': case.status,
            'changed_at': case.status_changed_at.isoformat() if case.status_changed_at else None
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
        
        # Always update the parent case assignment to the LAST analyst who took an event
        case = event.case
        case.assigned_to = username
        case.assigned_analyst = user.full_name
        case.assignment_date = datetime.utcnow()
        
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

    # ==================== v1.4: CASE-LEVEL ACTION ENDPOINTS ====================
    
    @app.route('/api/cim/cases/<cim_number>/take', methods=['POST'])
    def cim_take_case(cim_number):
        """Analyst takes ownership of a case (v1.7.5: Auto-substatus to in_progress)
        
        Request body:
            {
                "username": "jdoe"
            }
        
        Returns:
            {
                "success": true,
                "cim_number": "CIM-2025-04523",
                "owner": "jdoe",
                "owner_name": "John Doe",
                "taken_at": "2025-10-11T14:30:00",
                "status": "open",
                "substatus": "in_progress"
            }
        """
        from state_manager import take_case
        
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400
        
        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404
        
        # Check if case is already taken
        if case.assigned_to and case.assigned_to != username:
            return jsonify({
                'error': 'Case already taken',
                'current_owner': case.assigned_to,
                'current_owner_name': case.owner_name
            }), 409  # Conflict
        
        # v1.7.5: Use state_manager to handle ownership + state/substatus change
        success, result = take_case(cim_number, username, user.full_name)
        
        if not success:
            return jsonify({'error': result}), 400
        
        case = result
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'owner': username,
            'owner_name': user.full_name,
            'taken_at': case.assignment_date.isoformat() if case.assignment_date else None,
            'status': case.status,
            'substatus': case.substatus
        })
    
    @app.route('/api/cim/cases/<cim_number>/reject', methods=['POST'])
    def cim_reject_case(cim_number):
        """Reject a case (release ownership)
        
        Request body:
            {
                "username": "jdoe"  # Current owner, for verification
            }
        
        Returns:
            {
                "success": true,
                "cim_number": "CIM-2025-04523",
                "previous_owner": "jdoe"
            }
        """
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400
        
        # Verify the user owns this case
        if case.assigned_to != username:
            return jsonify({
                'error': 'Cannot reject case you do not own',
                'current_owner': case.assigned_to
            }), 403  # Forbidden
        
        # Clear assignment and revert to NEW status
        previous_owner = case.assigned_to
        previous_owner_name = case.owner_name
        
        case.assigned_to = None
        case.owner_name = None
        case.assigned_analyst = None  # Keep legacy field in sync
        case.assignment_date = None
        
        # v1.7.6.4: Revert status when releasing ownership
        case.status = 'new'
        case.substatus = None
        case.status_changed_at = datetime.utcnow()
        case.status_changed_by = username
        case.substatus_changed_at = None
        
        case.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'previous_owner': previous_owner,
            'previous_owner_name': previous_owner_name,
            'status': case.status,
            'substatus': case.substatus
        })
    
    @app.route('/api/cim/cases/<cim_number>/steal', methods=['POST'])
    def cim_steal_case(cim_number):
        """Steal a case from another analyst
        
        Request body:
            {
                "username": "asmith"  # New owner
            }
        
        Returns:
            {
                "success": true,
                "cim_number": "CIM-2025-04523",
                "previous_owner": "jdoe",
                "previous_owner_name": "John Doe",
                "new_owner": "asmith",
                "new_owner_name": "Alice Smith",
                "stolen_at": "2025-10-11T14:35:00"
            }
        """
        case = CIMCase.query.get_or_404(cim_number)
        data = request.json
        
        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400
        
        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404
        
        # Check if case is unassigned
        if not case.assigned_to:
            return jsonify({
                'error': 'Cannot steal unassigned case',
                'hint': 'Use /take endpoint instead'
            }), 400  # Bad Request
        
        # Check if trying to steal own case
        if case.assigned_to == username:
            return jsonify({
                'error': 'Cannot steal case you already own'
            }), 400  # Bad Request
        
        # Record previous owner
        previous_owner = case.assigned_to
        previous_owner_name = case.owner_name
        
        # Transfer ownership
        case.assigned_to = username
        case.owner_name = user.full_name
        case.assigned_analyst = user.full_name  # Keep legacy field in sync
        case.assignment_date = datetime.utcnow()
        case.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cim_number': cim_number,
            'previous_owner': previous_owner,
            'previous_owner_name': previous_owner_name,
            'new_owner': username,
            'new_owner_name': user.full_name,
            'stolen_at': case.assignment_date.isoformat()
        })

    # ==================== v1.5: BULK OPERATIONS ====================

    @app.route('/api/cim/cases/bulk/take', methods=['POST'])
    def cim_bulk_take_cases():
        """Bulk assign unowned cases to the requesting analyst."""
        data = request.json or {}

        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400

        raw_case_numbers = data.get('case_numbers')
        if not isinstance(raw_case_numbers, list):
            return jsonify({'error': 'case_numbers must be a non-empty list'}), 400

        normalised = _normalize_case_numbers(raw_case_numbers)
        if not normalised:
            return jsonify({'error': 'case_numbers must contain at least one valid case id'}), 400

        if len(normalised) > MAX_BULK_SELECTION:
            return jsonify({
                'error': f'Maximum of {MAX_BULK_SELECTION} cases per bulk operation',
                'requested': len(normalised)
            }), 400

        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404

        bulk_operation = _create_bulk_operation('take', username, normalised)

        results = []
        success_count = 0
        failure_count = 0
        skipped_count = 0

        for case_number in normalised:
            case = CIMCase.query.get(case_number)
            if not case:
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    'Case not found'
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': 'Case not found'
                })
                failure_count += 1
                continue

            # Case owned by someone else.
            if case.assigned_to and case.assigned_to != username:
                message = f"Case owned by {case.owner_name or case.assigned_to}"
                metadata = {
                    'current_owner': case.assigned_to,
                    'current_owner_name': case.owner_name
                }
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    message,
                    metadata
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': message,
                    'metadata': metadata
                })
                failure_count += 1
                continue

            # Already assigned to requesting analyst.
            if case.assigned_to == username:
                message = 'Already assigned to requested user'
                metadata = {
                    'current_owner': case.assigned_to,
                    'current_owner_name': case.owner_name
                }
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'skipped',
                    message,
                    metadata
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'skipped',
                    'message': message,
                    'metadata': metadata
                })
                skipped_count += 1
                continue

            timestamp = datetime.utcnow()
            case.assigned_to = username
            case.owner_name = user.full_name
            case.assigned_analyst = user.full_name
            case.assignment_date = timestamp
            case.updated_at = timestamp

            metadata = {
                'new_owner': username,
                'new_owner_name': user.full_name
            }
            _record_bulk_case_result(
                bulk_operation,
                case_number,
                'success',
                'Case assigned',
                metadata
            )
            results.append({
                'cim_number': case_number,
                'outcome': 'success',
                'message': 'Case assigned',
                'metadata': metadata
            })
            success_count += 1

        status = _finalize_bulk_operation(
            bulk_operation,
            success_count,
            failure_count,
            skipped_count
        )

        db.session.commit()

        return jsonify({
            'bulk_id': bulk_operation.bulk_id,
            'operation': 'take',
            'status': status,
            'message': bulk_operation.summary,
            'counts': {
                'requested': bulk_operation.case_count,
                'success': success_count,
                'failed': failure_count,
                'skipped': skipped_count
            },
            'initiated_by': {
                'username': user.username,
                'full_name': actor_name
            },
            'results': results
        })

    @app.route('/api/cim/cases/bulk/steal', methods=['POST'])
    def cim_bulk_steal_cases():
        """Bulk transfer ownership of cases to the requesting analyst."""
        data = request.json or {}

        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400

        raw_case_numbers = data.get('case_numbers')
        if not isinstance(raw_case_numbers, list):
            return jsonify({'error': 'case_numbers must be a non-empty list'}), 400

        normalised = _normalize_case_numbers(raw_case_numbers)
        if not normalised:
            return jsonify({'error': 'case_numbers must contain at least one valid case id'}), 400

        if len(normalised) > MAX_BULK_SELECTION:
            return jsonify({
                'error': f'Maximum of {MAX_BULK_SELECTION} cases per bulk operation',
                'requested': len(normalised)
            }), 400

        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404

        bulk_operation = _create_bulk_operation('steal', username, normalised)

        results = []
        success_count = 0
        failure_count = 0
        skipped_count = 0

        for case_number in normalised:
            case = CIMCase.query.get(case_number)
            if not case:
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    'Case not found'
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': 'Case not found'
                })
                failure_count += 1
                continue

            if not case.assigned_to:
                message = 'Case is not assigned; use bulk take instead'
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    message
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': message
                })
                failure_count += 1
                continue

            if case.assigned_to == username:
                message = 'Already assigned to requested user'
                metadata = {
                    'current_owner': case.assigned_to,
                    'current_owner_name': case.owner_name
                }
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'skipped',
                    message,
                    metadata
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'skipped',
                    'message': message,
                    'metadata': metadata
                })
                skipped_count += 1
                continue

            previous_owner = case.assigned_to
            previous_owner_name = case.owner_name

            timestamp = datetime.utcnow()
            case.assigned_to = username
            case.owner_name = user.full_name
            case.assigned_analyst = user.full_name
            case.assignment_date = timestamp
            case.updated_at = timestamp

            metadata = {
                'previous_owner': previous_owner,
                'previous_owner_name': previous_owner_name,
                'new_owner': username,
                'new_owner_name': user.full_name
            }
            _record_bulk_case_result(
                bulk_operation,
                case_number,
                'success',
                'Case reassigned to analyst',
                metadata
            )
            results.append({
                'cim_number': case_number,
                'outcome': 'success',
                'message': 'Case reassigned to analyst',
                'metadata': metadata
            })
            success_count += 1

        status = _finalize_bulk_operation(
            bulk_operation,
            success_count,
            failure_count,
            skipped_count
        )

        db.session.commit()

        return jsonify({
            'bulk_id': bulk_operation.bulk_id,
            'operation': 'steal',
            'status': status,
            'message': bulk_operation.summary,
            'counts': {
                'requested': bulk_operation.case_count,
                'success': success_count,
                'failed': failure_count,
                'skipped': skipped_count
            },
            'initiated_by': {
                'username': user.username,
                'full_name': actor_name
            },
            'results': results
        })

    @app.route('/api/cim/cases/bulk/reply', methods=['POST'])
    def cim_bulk_reply_cases():
        """Bulk send replies to selected case reporters."""
        data = request.json or {}

        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400

        raw_case_numbers = data.get('case_numbers')
        if not isinstance(raw_case_numbers, list):
            return jsonify({'error': 'case_numbers must be a non-empty list'}), 400

        normalised = _normalize_case_numbers(raw_case_numbers)
        if not normalised:
            return jsonify({'error': 'case_numbers must contain at least one valid case id'}), 400

        if len(normalised) > MAX_BULK_SELECTION:
            return jsonify({
                'error': f'Maximum of {MAX_BULK_SELECTION} cases per bulk operation',
                'requested': len(normalised)
            }), 400

        body = data.get('body', '')
        if not isinstance(body, str) or not body.strip():
            return jsonify({'error': 'Message body required'}), 400
        message_body = body.strip()

        subject_template = data.get('subject')
        message_subject_override = subject_template.strip() if isinstance(subject_template, str) and subject_template.strip() else None

        mark_as_awaiting = data.get('mark_as_awaiting_reporter', True)
        mark_as_awaiting = bool(mark_as_awaiting)

        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404

        bulk_operation = _create_bulk_operation('reply', username, normalised)
        bulk_reply_id = f"BULK-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid4().hex[:6].upper()}"

        results = []
        success_count = 0
        failure_count = 0

        for case_number in normalised:
            case = CIMCase.query.get(case_number)
            if not case:
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    'Case not found'
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': 'Case not found'
                })
                failure_count += 1
                continue

            # Ensure reporter email exists
            if not case.reporter_email:
                message = 'Case reporter email missing'
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    message
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': message
                })
                failure_count += 1
                continue

            effective_subject = message_subject_override or f"Re: {case.subject}"

            # Get next sequence number
            last_corr = case.correspondence.order_by(
                CIMCorrespondence.seq_id.desc()
            ).first()
            next_seq = (last_corr.seq_id + 1) if last_corr else 1

            case_num = case.cim_number.split('-')[-1]
            message_id = f"<cim{case_num}-{next_seq:03d}@csirt.company.com>"

            email_sim.send_email(
                from_addr='csirt@company.com',
                to_addr=case.reporter_email,
                subject=effective_subject,
                body=message_body,
                message_id=message_id
            )

            corr = CIMCorrespondence(
                cim_number=case.cim_number,
                seq_id=next_seq,
                direction='outbound',
                from_address='csirt@company.com',
                to_address=case.reporter_email,
                subject=effective_subject,
                body=message_body,
                message_id=message_id,
                inc_triggered=False,
                triggered_by_analyst=user.full_name or username,
                is_bulk_reply=True,
                bulk_reply_id=bulk_reply_id,
                # v1.7.6.7: Set correspondence working analyst
                working_analyst=username,
                working_analyst_name=user.full_name,
                taken_at=datetime.utcnow(),
                work_status='working'
            )
            db.session.add(corr)

            case.iteration_count += 1
            
            # v1.7.6.7: Auto-assign case to user sending reply if unassigned
            if not case.assigned_to:
                case.assigned_to = username
                case.owner_name = user.full_name
                case.assigned_analyst = username  # Legacy field
                case.assignment_date = datetime.utcnow()
            
            # v1.7.6.4: Fix substatus handling when marking as awaiting reporter
            if mark_as_awaiting:
                # Keep status as 'open', change substatus to 'awaiting_reporter'
                if case.status == 'new':
                    case.status = 'open'
                    case.status_changed_at = datetime.utcnow()
                    case.status_changed_by = username
                
                case.substatus = 'awaiting_reporter'
                case.substatus_changed_at = datetime.utcnow()
            
            case.updated_at = datetime.utcnow()

            metadata = {
                'bulk_reply_id': bulk_reply_id,
                'seq_id': next_seq,
                'message_id': message_id,
                'subject': effective_subject
            }
            _record_bulk_case_result(
                bulk_operation,
                case.cim_number,
                'success',
                'Reply sent to reporter',
                metadata
            )
            results.append({
                'cim_number': case.cim_number,
                'outcome': 'success',
                'message': 'Reply sent to reporter',
                'metadata': metadata
            })
            success_count += 1

        status = _finalize_bulk_operation(
            bulk_operation,
            success_count,
            failure_count,
            skipped_count=0
        )

        result_payload = dict(bulk_operation.result_json or {})
        result_payload.update({
            'bulk_reply_id': bulk_reply_id,
            'subject': message_subject_override or None,
            'mark_as_awaiting_reporter': mark_as_awaiting
        })
        bulk_operation.result_json = result_payload

        db.session.commit()

        return jsonify({
            'bulk_id': bulk_operation.bulk_id,
            'bulk_reply_id': bulk_reply_id,
            'operation': 'reply',
            'status': status,
            'message': bulk_operation.summary,
            'counts': {
                'requested': bulk_operation.case_count,
                'success': success_count,
                'failed': failure_count,
                'skipped': 0
            },
            'initiated_by': {
                'username': user.username,
                'full_name': user.full_name
            },
            'request': {
                'subject': message_subject_override,
                'mark_as_awaiting_reporter': mark_as_awaiting
            },
            'results': results
        })

    @app.route('/api/cim/cases/bulk/escalate', methods=['POST'])
    def cim_bulk_escalate_cases():
        """Bulk escalate cases to a new or existing incident."""
        data = request.json or {}

        username = data.get('username')
        if not username:
            return jsonify({'error': 'Username required'}), 400

        raw_case_numbers = data.get('case_numbers')
        if not isinstance(raw_case_numbers, list):
            return jsonify({'error': 'case_numbers must be a non-empty list'}), 400

        normalised = _normalize_case_numbers(raw_case_numbers)
        if not normalised:
            return jsonify({'error': 'case_numbers must contain at least one valid case id'}), 400

        if len(normalised) > MAX_BULK_SELECTION:
            return jsonify({
                'error': f'Maximum of {MAX_BULK_SELECTION} cases per bulk operation',
                'requested': len(normalised)
            }), 400

        user = User.query.filter_by(username=username, active=True).first()
        if not user:
            return jsonify({'error': 'User not found or inactive'}), 404

        action = (data.get('action') or 'link_existing').lower()
        if action not in ('link_existing', 'create_new'):
            return jsonify({'error': "Action must be 'link_existing' or 'create_new'"}), 400

        incident_reason = data.get('reason', 'Bulk escalation from CIM')
        actor_name = user.full_name or username

        created_new_incident = False
        incident_metadata = {}
        incident = None

        if action == 'link_existing':
            inc_number = data.get('inc_number')
            if not inc_number:
                return jsonify({'error': 'inc_number required for link_existing action'}), 400

            incident = INCIncident.query.get(inc_number)
            if not incident:
                return jsonify({'error': 'Incident not found'}), 404

        else:
            incident_title = data.get('incident_title')
            if not incident_title or not isinstance(incident_title, str) or not incident_title.strip():
                return jsonify({'error': 'incident_title required when creating new incident'}), 400

            incident_type = (data.get('incident_type') or 'general').strip()
            severity = (data.get('severity') or 'medium').strip()
            priority = (data.get('priority') or 'p3').strip()
            description = data.get('incident_description') or ''

            inc_number = _generate_inc_number()
            incident = INCIncident(
                inc_number=inc_number,
                incident_type=incident_type,
                title=incident_title.strip(),
                description=description.strip(),
                severity=severity,
                priority=priority,
                status='new',
                incident_commander=actor_name,
                assigned_to=username,
                assignment_date=datetime.utcnow()
            )
            incident.linked_cim_count = 0
            db.session.add(incident)
            db.session.flush()

            creation_timeline = INCTimeline(
                inc_number=inc_number,
                entry_type='inc_action',
                description=f'Incident created via bulk escalation by {actor_name}',
                actor=actor_name,
                icon='🚀',
                metadata_json={
                    'bulk_operation_type': 'escalate',
                    'bulk_initiator': username
                }
            )
            db.session.add(creation_timeline)
            created_new_incident = True

            incident_metadata = {
                'incident_title': incident_title.strip(),
                'incident_type': incident_type,
                'severity': severity,
                'priority': priority
            }

        bulk_operation = _create_bulk_operation('escalate', username, normalised)

        results = []
        success_count = 0
        failure_count = 0
        skipped_count = 0
        linked_case_numbers = []

        existing_links = {
            link.cim_number: link
            for link in incident.cim_links.filter_by(link_status='active').all()
        }

        for case_number in normalised:
            case = CIMCase.query.get(case_number)
            if not case:
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    'Case not found'
                )
                results.append({
                    'cim_number': case_number,
                    'outcome': 'failed',
                    'message': 'Case not found'
                })
                failure_count += 1
                continue

            if case.linked_inc and case.linked_inc != incident.inc_number:
                message = f"Already escalated to incident {case.linked_inc}"
                metadata = {'linked_inc': case.linked_inc}
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'failed',
                    message,
                    metadata
                )
                results.append({
                    'cim_number': case.cim_number,
                    'outcome': 'failed',
                    'message': message,
                    'metadata': metadata
                })
                failure_count += 1
                continue

            if case.cim_number in existing_links:
                message = 'Case already linked to target incident'
                metadata = {'inc_number': incident.inc_number}
                _record_bulk_case_result(
                    bulk_operation,
                    case_number,
                    'skipped',
                    message,
                    metadata
                )
                results.append({
                    'cim_number': case.cim_number,
                    'outcome': 'skipped',
                    'message': message,
                    'metadata': metadata
                })
                skipped_count += 1
                continue

            link = INCCIMLink(
                inc_number=incident.inc_number,
                cim_number=case.cim_number,
                linked_by=actor_name,
                link_reason=incident_reason,
                is_primary=created_new_incident and success_count == 0
            )
            db.session.add(link)

            timestamp = datetime.utcnow()
            case.linked_inc = incident.inc_number
            case.status = 'escalated_to_inc'
            case.escalation_date = timestamp
            case.updated_at = timestamp

            metadata = {
                'inc_number': incident.inc_number,
                'linked_at': timestamp.isoformat()
            }
            _record_bulk_case_result(
                bulk_operation,
                case.cim_number,
                'success',
                'Case escalated to incident',
                metadata
            )
            results.append({
                'cim_number': case.cim_number,
                'outcome': 'success',
                'message': 'Case escalated to incident',
                'metadata': metadata
            })
            linked_case_numbers.append(case.cim_number)
            success_count += 1

        status = _finalize_bulk_operation(
            bulk_operation,
            success_count,
            failure_count,
            skipped_count
        )

        if success_count > 0:
            summary_list = ', '.join(linked_case_numbers[:5])
            if success_count > 5:
                summary_list = f"{summary_list}, …"

            timeline_entry = INCTimeline(
                inc_number=incident.inc_number,
                entry_type='cim_event',
                description=f'Bulk escalation linked {success_count} case(s)',
                actor=actor_name,
                related_cim=linked_case_numbers[0] if linked_case_numbers else None,
                icon='🔗',
                metadata_json={
                    'cases': linked_case_numbers,
                    'bulk_operation_id': bulk_operation.bulk_id,
                    'summary': summary_list
                }
            )
            db.session.add(timeline_entry)

            if created_new_incident:
                incident.linked_cim_count = success_count
            else:
                incident.linked_cim_count = (incident.linked_cim_count or 0) + success_count

        result_payload = dict(bulk_operation.result_json or {})
        result_payload.update({
            'incident': {
                'inc_number': incident.inc_number,
                'created': created_new_incident,
                'title': incident.title,
                'status': incident.status,
                'url': f"/inc/{incident.inc_number}"
            },
            'linked_cases': linked_case_numbers,
            'reason': incident_reason
        })
        result_payload.update(incident_metadata)
        bulk_operation.result_json = result_payload

        db.session.commit()

        return jsonify({
            'bulk_id': bulk_operation.bulk_id,
            'operation': 'escalate',
            'status': status,
            'message': bulk_operation.summary,
            'counts': {
                'requested': bulk_operation.case_count,
                'success': success_count,
                'failed': failure_count,
                'skipped': skipped_count
            },
            'initiated_by': {
                'username': user.username,
                'full_name': user.full_name
            },
            'incident': {
                'inc_number': incident.inc_number,
                'created': created_new_incident,
                'title': incident.title,
                'status': incident.status
            },
            'results': results
        })

    @app.route('/api/cim/cases/bulk/<bulk_id>/status', methods=['GET'])
    def cim_bulk_operation_status(bulk_id):
        """Retrieve status and results of a bulk CIM operation."""
        bulk_operation = CIMBulkOperation.query.filter_by(bulk_id=bulk_id).first()
        if not bulk_operation:
            return jsonify({'error': 'Bulk operation not found'}), 404

        payload = _build_bulk_operation_payload(bulk_operation)
        return jsonify(payload)

    @app.route('/api/cim/cases/<cim_number>/events', methods=['GET'])
    def cim_get_case_events(cim_number):
        """Return full correspondence timeline for a case."""
        case = CIMCase.query.get_or_404(cim_number)

        correspondence = case.correspondence.order_by(
            CIMCorrespondence.timestamp.asc()
        ).all()

        events = []
        for item in correspondence:
            events.append({
                'id': item.id,
                'seq_id': item.seq_id,
                'timestamp': item.timestamp.isoformat() if item.timestamp else None,
                'direction': item.direction,
                'from': item.from_address,
                'to': item.to_address,
                'subject': item.subject,
                'body': item.body,
                'work_status': item.work_status,
                'working_analyst': item.working_analyst,
                'working_analyst_name': item.working_analyst_name,
                'taken_at': item.taken_at.isoformat() if item.taken_at else None,
                'is_bulk_reply': item.is_bulk_reply,
                'bulk_reply_id': item.bulk_reply_id
            })

        return jsonify({
            'case_number': case.cim_number,
            'status': case.status,
            'priority': case.priority,
            'assigned_to': case.assigned_to,
            'owner_name': case.owner_name,
            'linked_incident': case.linked_inc,
            'events': events
        })

    # v1.7.5: State management API endpoints
    
    @app.route('/api/cim/cases/<cim_number>/validate-transition', methods=['POST'])
    def cim_validate_transition(cim_number):
        """Validate a state or substatus transition before applying it."""
        from state_manager import validate_state_transition, validate_substatus_transition
        
        case = CIMCase.query.get_or_404(cim_number)
        data = request.get_json()
        
        to_state = data.get('to_state')
        to_substatus = data.get('to_substatus')
        
        current_state = case.status
        current_substatus = case.substatus
        
        result = {
            'valid': True,
            'from_state': current_state,
            'from_substatus': current_substatus,
            'to_state': to_state or current_state,
            'to_substatus': to_substatus or current_substatus,
            'messages': []
        }
        
        # Validate state transition if requested
        if to_state and to_state != current_state:
            is_valid, error_msg = validate_state_transition(current_state, to_state)
            if not is_valid:
                result['valid'] = False
                result['messages'].append(error_msg)
        
        # Validate substatus transition if requested
        if to_substatus and to_substatus != current_substatus:
            target_state = to_state or current_state
            if target_state == 'open':
                is_valid, error_msg = validate_substatus_transition(current_substatus, to_substatus)
                if not is_valid:
                    result['valid'] = False
                    result['messages'].append(error_msg)
        
        if result['valid']:
            result['messages'].append('Transition is valid')
        
        return jsonify(result)
    
    @app.route('/api/cim/cases/<cim_number>/change-state', methods=['POST'])
    def cim_change_state(cim_number):
        """Change case state and/or substatus with validation and history logging."""
        from state_manager import change_case_state
        
        if 'username' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        
        new_state = data.get('new_state')
        new_substatus = data.get('new_substatus')
        transition_type = data.get('transition_type', 'manual')
        trigger = data.get('trigger')
        reason_comment = data.get('reason_comment')
        
        # Make the change
        success, result = change_case_state(
            cim_number=cim_number,
            new_state=new_state,
            new_substatus=new_substatus,
            changed_by=session['username'],
            transition_type=transition_type,
            trigger=trigger,
            reason_comment=reason_comment
        )
        
        if not success:
            return jsonify({'error': result}), 400
        
        case = result
        
        # v1.7.8.1: Auto-complete all non-completed events when resolving/closing
        completed_events_count = 0
        if new_state in ['resolved', 'closed']:
            current_user = User.query.filter_by(username=session['username'], active=True).first()
            actor_name = current_user.full_name if current_user else session['username']
            
            # Get all events that are NOT already completed
            pending_events = CIMCorrespondence.query.filter(
                CIMCorrespondence.cim_number == cim_number,
                CIMCorrespondence.work_status != 'completed'
            ).all()
            
            for event in pending_events:
                event.work_status = 'completed'
                event.working_analyst = session['username']
                event.working_analyst_name = actor_name
                completed_events_count += 1
            
            if completed_events_count > 0:
                db.session.commit()
                print(f"[v1.7.8.1] Auto-completed {completed_events_count} events for {cim_number} via change-state")
        
        response = {
            'success': True,
            'case_number': case.cim_number,
            'new_state': case.status,
            'new_substatus': case.substatus,
            'changed_at': case.status_changed_at.isoformat() if case.status_changed_at else None
        }
        
        # Add auto-completed events info if any
        if completed_events_count > 0:
            response['auto_completed_events'] = completed_events_count
        
        return jsonify(response)
    
    @app.route('/api/cim/cases/<cim_number>/available-transitions', methods=['GET'])
    def cim_get_available_transitions(cim_number):
        """Get available state transitions for a case."""
        from state_manager import get_available_transitions, get_state_metadata, get_substatus_metadata
        
        result = get_available_transitions(cim_number)
        if not result:
            return jsonify({'error': 'Case not found'}), 404
        
        # Enhance with metadata
        current_state = result['current']['state']
        current_substatus = result['current']['substatus']
        
        result['current']['state_metadata'] = get_state_metadata(current_state)
        if current_substatus:
            result['current']['substatus_metadata'] = get_substatus_metadata(current_substatus)
        
        return jsonify(result)
    
    @app.route('/api/cim/cases/<cim_number>/state-history', methods=['GET'])
    def cim_get_state_history(cim_number):
        """Get complete state/substatus history for a case."""
        from state_manager import get_case_history, get_state_duration
        
        case = CIMCase.query.get_or_404(cim_number)
        
        # Get history
        limit = request.args.get('limit', type=int)
        history = get_case_history(cim_number, limit=limit)
        
        # Get current state duration
        duration_info = get_state_duration(cim_number)
        
        # Format history
        history_list = []
        for h in history:
            history_list.append({
                'id': h.id,
                'previous_state': h.previous_state,
                'new_state': h.new_state,
                'previous_substatus': h.previous_substatus,
                'new_substatus': h.new_substatus,
                'changed_by': h.changed_by,
                'changed_at': h.changed_at.isoformat(),
                'transition_type': h.transition_type,
                'trigger': h.trigger,
                'reason_comment': h.reason_comment,
                'duration_in_previous': h.duration_in_previous
            })
        
        return jsonify({
            'case_number': case.cim_number,
            'current_state': case.status,
            'current_substatus': case.substatus,
            'duration_info': duration_info,
            'history_count': len(history_list),
            'history': history_list
        })
