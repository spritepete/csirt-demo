# Phase 1: Core Infrastructure - Database Models

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import JSON

db = SQLAlchemy()

# ==================== USER & AUTHENTICATION MODELS ====================

class User(db.Model):
    __tablename__ = 'users'
    
    username = db.Column(db.String(50), primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # analyst1, analyst2, analyst3
    email = db.Column(db.String(255), nullable=False)
    login_password = db.Column(db.String(100), nullable=False)  # Simple password for demo
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships - items assigned to this user
    cim_cases = db.relationship('CIMCase', backref='assigned_user', lazy='dynamic', foreign_keys='CIMCase.assigned_to')
    inc_incidents = db.relationship('INCIncident', backref='assigned_user', lazy='dynamic', foreign_keys='INCIncident.assigned_to')
    inv_investigations = db.relationship('INVInvestigation', backref='assigned_user', lazy='dynamic', foreign_keys='INVInvestigation.assigned_to')
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

# ==================== CIM APP MODELS ====================

class CIMCase(db.Model):
    __tablename__ = 'cim_cases'
    
    cim_number = db.Column(db.String(20), primary_key=True)  # CIM-2025-04523
    reporter_email = db.Column(db.String(255), nullable=False)
    reporter_name = db.Column(db.String(255))
    subject = db.Column(db.Text, nullable=False)
    initial_report = db.Column(db.Text)
    
    status = db.Column(db.String(50), default='new')  # new, open, resolved, closed
    priority = db.Column(db.String(20), default='medium')
    
    # v1.7.5: Substatus tracking (within OPEN state)
    substatus = db.Column(db.String(50))  # in_progress, awaiting_reporter, awaiting_analyst
    status_changed_at = db.Column(db.DateTime)
    substatus_changed_at = db.Column(db.DateTime)
    status_changed_by = db.Column(db.String(50), db.ForeignKey('users.username'))
    
    linked_inc = db.Column(db.String(20))  # INC-2025-0891
    escalation_date = db.Column(db.DateTime)
    
    iteration_count = db.Column(db.Integer, default=0)
    assigned_analyst = db.Column(db.String(100))
    
    # v1.2: Role-based assignment
    assigned_to = db.Column(db.String(50), db.ForeignKey('users.username'))
    assignment_date = db.Column(db.DateTime)
    
    # v1.4: Case-level ownership for quick display (acts as owner_id/owner_name/taken_at)
    owner_name = db.Column(db.String(100))  # Cached owner name for display
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    correspondence = db.relationship('CIMCorrespondence', backref='case', lazy='dynamic', order_by='CIMCorrespondence.seq_id')


class CIMCorrespondence(db.Model):
    __tablename__ = 'cim_correspondence'
    
    id = db.Column(db.Integer, primary_key=True)
    cim_number = db.Column(db.String(20), db.ForeignKey('cim_cases.cim_number'), nullable=False)
    seq_id = db.Column(db.Integer, nullable=False)  # Sequence within case
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    direction = db.Column(db.String(20), nullable=False)  # inbound, outbound, internal
    
    from_address = db.Column(db.String(255))
    to_address = db.Column(db.String(255))
    subject = db.Column(db.Text)
    body = db.Column(db.Text)
    
    message_id = db.Column(db.String(255))  # <cim04523-001@csirt.company.com>
    in_reply_to = db.Column(db.String(255))
    
    attachments = db.Column(JSON)  # [{filename, size, path}]
    
    # INC-triggered metadata
    inc_triggered = db.Column(db.Boolean, default=False)
    triggered_by_inc = db.Column(db.String(20))
    triggered_by_analyst = db.Column(db.String(100))
    
    # Bulk reply tracking (v1.1)
    bulk_reply_id = db.Column(db.String(50))  # Unique ID for bulk operations
    is_bulk_reply = db.Column(db.Boolean, default=False)
    
    # v1.3: Event analyst assignment tracking
    working_analyst = db.Column(db.String(50), db.ForeignKey('users.username'))  # Who is working on this event
    working_analyst_name = db.Column(db.String(100))  # Cached name for display
    taken_at = db.Column(db.DateTime)  # When the event was taken
    work_status = db.Column(db.String(20), default='unassigned')  # unassigned, working, completed


# v1.7.5: State and substatus history tracking
class CIMStateHistory(db.Model):
    __tablename__ = 'cim_state_history'
    
    id = db.Column(db.Integer, primary_key=True)
    cim_number = db.Column(db.String(20), db.ForeignKey('cim_cases.cim_number'), nullable=False)
    
    # State tracking
    previous_state = db.Column(db.String(50))
    new_state = db.Column(db.String(50), nullable=False)
    
    # Substatus tracking (NEW in v1.7.5!)
    previous_substatus = db.Column(db.String(50))
    new_substatus = db.Column(db.String(50))
    
    # Who and when
    changed_by = db.Column(db.String(50), db.ForeignKey('users.username'), nullable=False)
    changed_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # How and why
    transition_type = db.Column(db.String(20), default='manual')  # manual, automatic, system
    trigger = db.Column(db.String(100))  # user_action, email_received, timeout, etc.
    reason_comment = db.Column(db.Text)
    
    # Metrics
    duration_in_previous = db.Column(db.Integer)  # seconds in previous state/substatus
    
    # Relationships
    case = db.relationship('CIMCase', backref='state_history', lazy=True)
    user = db.relationship('User', backref='state_changes', lazy=True)
    
    def __repr__(self):
        return f'<CIMStateHistory {self.cim_number}: {self.previous_state or "None"} → {self.new_state}>'


# v1.5: Bulk operation tracking
class CIMBulkOperation(db.Model):
    __tablename__ = 'cim_bulk_operations'

    id = db.Column(db.Integer, primary_key=True)
    bulk_id = db.Column(db.String(50), unique=True, nullable=False)
    operation_type = db.Column(db.String(50), nullable=False)  # take, steal, reply, escalate
    initiated_by = db.Column(db.String(50), db.ForeignKey('users.username'), nullable=False)
    case_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, completed, failed, partial
    summary = db.Column(db.Text)
    result_json = db.Column(JSON)  # Aggregate outcome snapshot

    initiator = db.relationship(
        'User',
        backref=db.backref('cim_bulk_operations_initiated', lazy='dynamic'),
        foreign_keys=[initiated_by]
    )
    case_results = db.relationship(
        'CIMBulkOperationCase',
        backref='bulk_operation',
        cascade='all, delete-orphan',
        lazy='dynamic'
    )


class CIMBulkOperationCase(db.Model):
    __tablename__ = 'cim_bulk_operation_cases'

    id = db.Column(db.Integer, primary_key=True)
    bulk_operation_id = db.Column(db.Integer, db.ForeignKey('cim_bulk_operations.id'), nullable=False)
    cim_number = db.Column(db.String(20), nullable=False)
    outcome = db.Column(db.String(20), nullable=False)  # success, skipped, failed
    message = db.Column(db.Text)  # Explanation for failure/skip
    metadata_json = db.Column(JSON)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ==================== INC APP MODELS ====================

class INCIncident(db.Model):
    __tablename__ = 'inc_incidents'
    
    inc_number = db.Column(db.String(20), primary_key=True)  # INC-2025-0891
    incident_type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    severity = db.Column(db.String(20), nullable=False)  # critical, high, medium, low
    priority = db.Column(db.String(20), nullable=False)  # p1, p2, p3, p4
    status = db.Column(db.String(50), nullable=False)  # new, active, in_progress, contained, resolved, closed
    
    incident_commander = db.Column(db.String(100))
    assigned_team = db.Column(db.String(100))
    
    # v1.2: Role-based assignment
    assigned_to = db.Column(db.String(50), db.ForeignKey('users.username'))
    assignment_date = db.Column(db.DateTime)
    
    # v1.7.6: Owner and Current Owner tracking
    owner = db.Column(db.String(50), db.ForeignKey('users.username'))  # First creator (immutable)
    owner_name = db.Column(db.String(100))  # Cached name for display
    created_by = db.Column(db.String(50))  # Username who created
    created_at_timestamp = db.Column(db.DateTime)  # When created
    
    current_owner = db.Column(db.String(50), db.ForeignKey('users.username'))  # Last modifier
    current_owner_name = db.Column(db.String(100))  # Cached name for display
    last_modified_by = db.Column(db.String(50))  # Username of last modifier
    last_modified_at = db.Column(db.DateTime)  # When last modified
    
    # v1.7.6: Simplified status (open/resolved)
    simple_status = db.Column(db.String(20), default='open')  # 'open' or 'resolved'
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    closed_at = db.Column(db.DateTime)
    
    linked_cim_count = db.Column(db.Integer, default=0)
    linked_inv_count = db.Column(db.Integer, default=0)
    
    iocs_json = db.Column(JSON)  # {domains: [], ips: [], emails: []}
    
    # Relationships
    timeline = db.relationship('INCTimeline', backref='incident', lazy='dynamic', order_by='INCTimeline.timestamp.desc()')
    cim_links = db.relationship('INCCIMLink', backref='incident', lazy='dynamic')
    inv_links = db.relationship('INCINVLink', backref='incident', lazy='dynamic')


class INCTimeline(db.Model):
    __tablename__ = 'inc_timeline'
    
    id = db.Column(db.Integer, primary_key=True)
    inc_number = db.Column(db.String(20), db.ForeignKey('inc_incidents.inc_number'), nullable=False)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    entry_type = db.Column(db.String(50), nullable=False)  # inc_action, cim_event, inv_event, internal_note
    event_category = db.Column(db.String(50))
    
    description = db.Column(db.Text, nullable=False)
    actor = db.Column(db.String(100))
    actor_type = db.Column(db.String(50))
    
    related_cim = db.Column(db.String(20))
    related_inv = db.Column(db.String(20))
    related_cim_correspondence_seq = db.Column(db.Integer)
    
    status = db.Column(db.String(50))
    icon = db.Column(db.String(20))
    metadata_json = db.Column(JSON)
    
    # Bulk action tracking (v1.1)
    bulk_action_type = db.Column(db.String(50))  # bulk_reply, bulk_notify, etc.
    bulk_reply_id = db.Column(db.String(50))  # Links to CIMCorrespondence.bulk_reply_id
    affected_cases_count = db.Column(db.Integer)


class INCCIMLink(db.Model):
    __tablename__ = 'inc_cim_links'
    
    id = db.Column(db.Integer, primary_key=True)
    inc_number = db.Column(db.String(20), db.ForeignKey('inc_incidents.inc_number'), nullable=False)
    cim_number = db.Column(db.String(20), nullable=False)
    
    linked_at = db.Column(db.DateTime, default=datetime.utcnow)
    linked_by = db.Column(db.String(100), nullable=False)
    link_reason = db.Column(db.Text)
    is_primary = db.Column(db.Boolean, default=False)
    
    link_status = db.Column(db.String(20), default='active')


class INCINVLink(db.Model):
    __tablename__ = 'inc_inv_links'
    
    id = db.Column(db.Integer, primary_key=True)
    inc_number = db.Column(db.String(20), db.ForeignKey('inc_incidents.inc_number'), nullable=False)
    inv_number = db.Column(db.String(20), nullable=False)
    
    linked_at = db.Column(db.DateTime, default=datetime.utcnow)
    linked_by = db.Column(db.String(100), nullable=False)
    is_primary = db.Column(db.Boolean, default=True)


# ==================== INV APP MODELS ====================

class INVInvestigation(db.Model):
    __tablename__ = 'inv_investigations'
    
    inv_number = db.Column(db.String(20), primary_key=True)  # INV-2025-00234
    action_type = db.Column(db.String(50), nullable=False)  # abuse_report_takedown, domain_suspension, csirt_coordination
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(50), nullable=False)  # draft, sent, acknowledged, in_progress, resolved, failed
    
    target_asset = db.Column(db.String(255), nullable=False)
    target_asset_type = db.Column(db.String(50))
    target_ip = db.Column(db.String(45))
    
    provider_name = db.Column(db.String(100), nullable=False)
    provider_contact = db.Column(db.String(255), nullable=False)
    provider_ticket_number = db.Column(db.String(100))
    
    linked_incidents = db.Column(JSON)  # ["INC-2025-0891"]
    primary_incident = db.Column(db.String(20))
    
    # v1.2: Role-based assignment
    assigned_to = db.Column(db.String(50), db.ForeignKey('users.username'))
    assignment_date = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sent_at = db.Column(db.DateTime)
    acknowledged_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)
    verified_at = db.Column(db.DateTime)
    
    time_to_acknowledge_minutes = db.Column(db.Integer)
    time_to_resolution_minutes = db.Column(db.Integer)
    
    evidence_files = db.Column(JSON)
    template_used = db.Column(db.String(100))
    
    # Relationships
    correspondence = db.relationship('INVCorrespondence', backref='investigation', lazy='dynamic', order_by='INVCorrespondence.seq_id')
    verifications = db.relationship('INVVerification', backref='investigation', lazy='dynamic')


class INVCorrespondence(db.Model):
    __tablename__ = 'inv_correspondence'
    
    id = db.Column(db.Integer, primary_key=True)
    inv_number = db.Column(db.String(20), db.ForeignKey('inv_investigations.inv_number'), nullable=False)
    seq_id = db.Column(db.Integer, nullable=False)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    direction = db.Column(db.String(20), nullable=False)  # outbound, inbound
    
    from_address = db.Column(db.String(255))
    to_address = db.Column(db.String(255))
    subject = db.Column(db.Text)
    body = db.Column(db.Text)
    
    message_id = db.Column(db.String(255))  # <inv00234-001@csirt.company.com>
    provider_ticket_extracted = db.Column(db.String(100))


class INVVerification(db.Model):
    __tablename__ = 'inv_verifications'
    
    id = db.Column(db.Integer, primary_key=True)
    inv_number = db.Column(db.String(20), db.ForeignKey('inv_investigations.inv_number'), nullable=False)
    
    verification_type = db.Column(db.String(50), nullable=False)  # dns_lookup, http_check, whois_check
    target = db.Column(db.String(255), nullable=False)
    
    verified_at = db.Column(db.DateTime, default=datetime.utcnow)
    result = db.Column(db.String(20), nullable=False)  # success, failed, inconclusive
    result_details = db.Column(JSON)


# ==================== PROVIDER DATABASE ====================

class ProviderContact(db.Model):
    __tablename__ = 'provider_contacts'
    
    id = db.Column(db.Integer, primary_key=True)
    provider_name = db.Column(db.String(100), nullable=False, unique=True)
    provider_type = db.Column(db.String(50), nullable=False)  # hosting_provider, registrar, isp, csirt
    
    abuse_email = db.Column(db.String(255), nullable=False)
    abuse_phone = db.Column(db.String(50))
    website = db.Column(db.String(255))
    country = db.Column(db.String(2))
    
    investigations_count = db.Column(db.Integer, default=0)
    successful_takedowns = db.Column(db.Integer, default=0)
    avg_response_time_hours = db.Column(db.Float)
    response_rate_percent = db.Column(db.Float)
    
    status = db.Column(db.String(20), default='active')
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
