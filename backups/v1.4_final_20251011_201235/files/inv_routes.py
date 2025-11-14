# INV Routes Module
from flask import render_template, request, jsonify
from datetime import datetime
from models import (db, INVInvestigation, INVCorrespondence, 
                    INVVerification, ProviderContact, INCIncident)
from email_sim import email_sim


def init_inv_routes(app):
    """Initialize INV application routes"""
    
    @app.route('/inv')
    def inv_app():
        """INV investigation management dashboard"""
        investigations = INVInvestigation.query.order_by(
            INVInvestigation.created_at.desc()
        ).all()
        
        return render_template('inv_app.html', investigations=investigations)
    
    
    @app.route('/inv/<inv_number>')
    def inv_detail(inv_number):
        """INV investigation detail view"""
        investigation = INVInvestigation.query.get_or_404(inv_number)
        
        # Get correspondence
        correspondence = investigation.correspondence.order_by(
            INVCorrespondence.timestamp.desc()
        ).all()
        
        # Get verifications
        verifications = investigation.verifications.order_by(
            INVVerification.verified_at.desc()
        ).all()
        
        # Get linked incident
        incident = None
        if investigation.primary_incident:
            incident = INCIncident.query.get(investigation.primary_incident)
        
        # Get provider info
        provider = ProviderContact.query.filter_by(
            provider_name=investigation.provider_name
        ).first()
        
        return render_template('inv_detail.html',
                             investigation=investigation,
                             correspondence=correspondence,
                             verifications=verifications,
                             incident=incident,
                             provider=provider)
    
    
    @app.route('/api/inv/<inv_number>/send-email', methods=['POST'])
    def inv_send_email(inv_number):
        """Send email to external party"""
        investigation = INVInvestigation.query.get_or_404(inv_number)
        data = request.json
        
        # Get next sequence number
        last_corr = investigation.correspondence.order_by(
            INVCorrespondence.seq_id.desc()
        ).first()
        next_seq = (last_corr.seq_id + 1) if last_corr else 1
        
        # Generate message ID
        inv_num = inv_number.split('-')[-1]
        message_id = f"<inv{inv_num}-{next_seq:03d}@csirt.company.com>"
        
        # Simulate sending email
        email_sim.send_email(
            from_addr='csirt@company.com',
            to_addr=investigation.provider_contact,
            subject=f"[{inv_number}] {data.get('subject', investigation.title)}",
            body=data.get('body', ''),
            message_id=message_id
        )
        
        # Record correspondence
        corr = INVCorrespondence(
            inv_number=inv_number,
            seq_id=next_seq,
            direction='outbound',
            from_address='csirt@company.com',
            to_address=investigation.provider_contact,
            subject=data.get('subject', investigation.title),
            body=data.get('body', ''),
            message_id=message_id
        )
        db.session.add(corr)
        
        # Update investigation
        if investigation.status == 'draft':
            investigation.status = 'sent'
            investigation.sent_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'inv_number': inv_number,
            'seq_id': next_seq,
            'message_id': message_id
        })
    
    
    @app.route('/api/inv/<inv_number>/assign', methods=['POST'])
    def inv_assign_user(inv_number):
        """Assign or reassign an investigation to a user"""
        from models import User
        
        investigation = INVInvestigation.query.get_or_404(inv_number)
        data = request.json
        
        username = data.get('username')
        
        # Validate user exists and is active
        if username:
            user = User.query.filter_by(username=username, active=True).first()
            if not user:
                return jsonify({'error': 'User not found or inactive'}), 404
        
        old_assignee = investigation.assigned_to
        investigation.assigned_to = username if username else None
        investigation.assignment_date = datetime.utcnow() if username else None
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'inv_number': inv_number,
            'old_assignee': old_assignee,
            'new_assignee': username,
            'assigned_user_name': user.full_name if username else None
        })
