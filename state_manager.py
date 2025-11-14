"""
CIM State Management Functions
v1.8.0 - State Flow Visualization & Metadata

This module provides:
- State and substatus transition validation
- History tracking for all state/substatus changes
- Helper functions for common state operations
- State metadata and visual indicators (v1.8.0)
- Available transitions and action suggestions (v1.8.0)
"""

from datetime import datetime
from models import db, CIMCase, CIMCorrespondence, CIMStateHistory

# =============================================================================
# STATE METADATA (v1.8.0)
# =============================================================================

STATE_METADATA = {
    'new': {
        'icon': '📨',
        'badge': '🆕 NEW',
        'color': 'blue',
        'css_class': 'badge-state-new',
        'description': 'New case waiting to be taken'
    },
    'open': {
        'icon': '📂',
        'badge': '🟢 OPEN',
        'color': 'green',
        'css_class': 'badge-state-open',
        'description': 'Case being actively worked'
    },
    'resolved': {
        'icon': '✓',
        'badge': '✅ RESOLVED',
        'color': 'success',
        'css_class': 'badge-state-resolved',
        'description': 'Issue addressed, awaiting closure'
    },
    'closed': {
        'icon': '🔒',
        'badge': '⚫ CLOSED',
        'color': 'gray',
        'css_class': 'badge-state-closed',
        'description': 'Case archived and finalized'
    },
    'hidden': {
        'icon': '⛔',
        'badge': '🚫 HIDDEN',
        'color': 'red',
        'css_class': 'badge-state-hidden',
        'description': 'Rejected or spam'
    }
}

SUBSTATUS_METADATA = {
    'in_progress': {
        'icon': '⚙️',
        'badge': '🔄 Working',
        'color': 'info',
        'css_class': 'badge-substatus-in-progress',
        'description': 'Analyst actively working'
    },
    'awaiting_reporter': {
        'icon': '⏳',
        'badge': '⏸️ Waiting',
        'color': 'warning',
        'css_class': 'badge-substatus-awaiting-reporter',
        'description': 'Waiting for reporter response'
    },
    'awaiting_analyst': {
        'icon': '🔔',
        'badge': '🔔 Needs Review',
        'color': 'primary',
        'css_class': 'badge-substatus-awaiting-analyst',
        'description': 'Reporter replied, needs attention'
    }
}

# =============================================================================
# VALIDATION RULES
# =============================================================================

# Allowed state transitions
ALLOWED_STATE_TRANSITIONS = {
    'new': ['open', 'hidden'],
    'open': ['resolved', 'hidden'],
    'resolved': ['open', 'closed'],
    'closed': [],
    'hidden': []
}

# Allowed substatus transitions (within OPEN state only)
ALLOWED_SUBSTATUS_TRANSITIONS = {
    None: ['in_progress'],
    'in_progress': ['awaiting_reporter', 'awaiting_analyst'],
    'awaiting_reporter': ['awaiting_analyst', 'in_progress'],
    'awaiting_analyst': ['in_progress', 'awaiting_reporter']
}

# =============================================================================
# VALIDATION FUNCTIONS
# =============================================================================

def validate_state_transition(from_state, to_state):
    """
    Check if state transition is valid
    
    Args:
        from_state: Current state
        to_state: Target state
        
    Returns:
        (is_valid: bool, error_message: str or None)
    """
    if from_state not in ALLOWED_STATE_TRANSITIONS:
        return False, f"Invalid source state: {from_state}"
    
    if to_state not in ALLOWED_STATE_TRANSITIONS[from_state]:
        return False, f"Transition from {from_state} to {to_state} not allowed"
    
    return True, None


def validate_substatus_transition(from_substatus, to_substatus):
    """
    Check if substatus transition is valid
    
    Args:
        from_substatus: Current substatus (can be None)
        to_substatus: Target substatus (can be None)
        
    Returns:
        (is_valid: bool, error_message: str or None)
    """
    # Treat unknown substatus as None
    if from_substatus not in ALLOWED_SUBSTATUS_TRANSITIONS:
        from_substatus = None
    
    # Allow clearing substatus (to None) from any substatus
    if to_substatus is None:
        return True, None
    
    # Check if transition is allowed
    allowed_targets = ALLOWED_SUBSTATUS_TRANSITIONS.get(from_substatus, [])
    if to_substatus not in allowed_targets:
        return False, f"Substatus transition from {from_substatus} to {to_substatus} not allowed"
    
    return True, None


# =============================================================================
# MAIN STATE CHANGE FUNCTION
# =============================================================================

def change_case_state(cim_number, new_state=None, new_substatus=None, 
                      changed_by='system', transition_type='manual', 
                      trigger=None, reason_comment=None):
    """
    Change case state and/or substatus with validation and history logging
    
    Args:
        cim_number: Case ID
        new_state: Target state (or None to keep current)
        new_substatus: Target substatus (or None to keep current)
        changed_by: Username making the change
        transition_type: 'manual', 'automatic', 'system'
        trigger: What triggered the change (e.g., 'take_action', 'email_received')
        reason_comment: Optional comment explaining the change
    
    Returns:
        (success: bool, case_or_error_message)
    """
    
    # Get the case
    case = CIMCase.query.get(cim_number)
    if not case:
        return False, f"Case {cim_number} not found"
    
    previous_state = case.status
    previous_substatus = case.substatus
    
    # Use current values if not changing
    target_state = new_state if new_state is not None else previous_state
    target_substatus = new_substatus if new_substatus is not None else previous_substatus
    
    # Nothing to change?
    if target_state == previous_state and target_substatus == previous_substatus:
        return True, case  # No change needed
    
    # Validate state transition (if changing)
    if target_state != previous_state:
        is_valid, error_msg = validate_state_transition(previous_state, target_state)
        if not is_valid:
            return False, error_msg
    
    # Validate substatus transition (if changing and state is OPEN)
    if target_substatus != previous_substatus and target_state == 'open':
        is_valid, error_msg = validate_substatus_transition(previous_substatus, target_substatus)
        if not is_valid:
            return False, error_msg
    
    # Calculate duration in previous state/substatus
    duration = None
    if target_state != previous_state and case.status_changed_at:
        duration = int((datetime.utcnow() - case.status_changed_at).total_seconds())
    elif target_substatus != previous_substatus and case.substatus_changed_at:
        duration = int((datetime.utcnow() - case.substatus_changed_at).total_seconds())
    
    try:
        # Update case
        now = datetime.utcnow()
        
        if target_state != previous_state:
            case.status = target_state
            case.status_changed_at = now
            case.status_changed_by = changed_by
        
        if target_substatus != previous_substatus:
            case.substatus = target_substatus
            case.substatus_changed_at = now
        
        # Clear substatus if not OPEN
        if target_state != 'open':
            case.substatus = None
        
        case.updated_at = now
        
        # Create history entry
        history = CIMStateHistory(
            cim_number=cim_number,
            previous_state=previous_state,
            new_state=target_state,
            previous_substatus=previous_substatus,
            new_substatus=case.substatus,  # Use actual substatus (may be None if not OPEN)
            changed_by=changed_by,
            changed_at=now,
            transition_type=transition_type,
            trigger=trigger,
            reason_comment=reason_comment,
            duration_in_previous=duration
        )
        
        db.session.add(history)
        db.session.commit()
        
        return True, case
        
    except Exception as e:
        db.session.rollback()
        return False, f"Database error: {str(e)}"


# =============================================================================
# HELPER FUNCTIONS FOR COMMON OPERATIONS
# =============================================================================

def take_case(cim_number, analyst_username, analyst_name):
    """
    Take a case (NEW -> OPEN with in_progress substatus)
    
    Args:
        cim_number: Case ID
        analyst_username: Username taking the case
        analyst_name: Full name of analyst
        
    Returns:
        (success: bool, case_or_error_message)
    """
    case = CIMCase.query.get(cim_number)
    if not case:
        return False, f"Case {cim_number} not found"
    
    if case.status != 'new':
        return False, f"Can only take NEW cases"
    
    # Update ownership
    case.assigned_to = analyst_username
    case.owner_name = analyst_name
    case.assignment_date = datetime.utcnow()
    
    # Change state to OPEN with in_progress substatus
    success, updated_case = change_case_state(
        cim_number=cim_number,
        new_state='open',
        new_substatus='in_progress',
        changed_by=analyst_username,
        transition_type='manual',
        trigger='take_action'
    )

    if not success:
        return success, updated_case

    # Auto-assign any unclaimed correspondence entries to the analyst
    events = updated_case.correspondence.order_by(CIMCorrespondence.seq_id.asc())
    touched = False
    for event in events:
        if event.work_status in (None, 'unassigned'):
            event.work_status = 'working'
            event.working_analyst = analyst_username
            event.working_analyst_name = analyst_name
            if not event.taken_at:
                event.taken_at = datetime.utcnow()
            touched = True

    if touched:
        db.session.commit()

    return True, updated_case


def send_email_to_reporter(cim_number, analyst_username):
    """
    Mark case as awaiting reporter response
    
    Args:
        cim_number: Case ID
        analyst_username: Username sending email
        
    Returns:
        (success: bool, case_or_error_message)
    """
    return change_case_state(
        cim_number=cim_number,
        new_substatus='awaiting_reporter',
        changed_by=analyst_username,
        transition_type='automatic',
        trigger='email_sent_to_reporter'
    )


def receive_email_from_reporter(cim_number):
    """
    Mark case as needing analyst attention (and auto-reopen if resolved)
    
    Args:
        cim_number: Case ID
        
    Returns:
        (success: bool, case_or_error_message)
    """
    case = CIMCase.query.get(cim_number)
    if not case:
        return False, f"Case {cim_number} not found"
    
    # Auto-reopen if resolved
    if case.status == 'resolved':
        return change_case_state(
            cim_number=cim_number,
            new_state='open',
            new_substatus='awaiting_analyst',
            changed_by='system',
            transition_type='automatic',
            trigger='email_received_from_reporter_autoreopen'
        )
    
    # Otherwise just update substatus
    return change_case_state(
        cim_number=cim_number,
        new_substatus='awaiting_analyst',
        changed_by='system',
        transition_type='automatic',
        trigger='email_received_from_reporter'
    )


def resolve_case(cim_number, analyst_username, reason=None):
    """
    Resolve a case (OPEN -> RESOLVED, clear substatus)
    
    Args:
        cim_number: Case ID
        analyst_username: Username resolving the case
        reason: Optional resolution comment
        
    Returns:
        (success: bool, case_or_error_message)
    """
    return change_case_state(
        cim_number=cim_number,
        new_state='resolved',
        new_substatus=None,  # Clear substatus when resolving
        changed_by=analyst_username,
        transition_type='manual',
        trigger='close_action',
        reason_comment=reason
    )


def reject_case(cim_number, analyst_username, reason):
    """
    Reject/hide a case (any state -> HIDDEN)
    
    Args:
        cim_number: Case ID
        analyst_username: Username rejecting the case
        reason: Required rejection comment
        
    Returns:
        (success: bool, case_or_error_message)
    """
    if not reason:
        return False, "Rejection reason is required"
    
    return change_case_state(
        cim_number=cim_number,
        new_state='hidden',
        new_substatus=None,  # Clear substatus when hiding
        changed_by=analyst_username,
        transition_type='manual',
        trigger='reject_action',
        reason_comment=reason
    )


# =============================================================================
# QUERY FUNCTIONS
# =============================================================================

def get_case_history(cim_number, limit=None):
    """
    Get state history for a case
    
    Args:
        cim_number: Case ID
        limit: Max number of records (or None for all)
        
    Returns:
        List of CIMStateHistory objects
    """
    query = CIMStateHistory.query.filter_by(cim_number=cim_number).order_by(
        CIMStateHistory.changed_at.desc()
    )
    
    if limit:
        query = query.limit(limit)
    
    return query.all()


def get_state_duration(cim_number):
    """
    Calculate how long case has been in current state/substatus
    
    Args:
        cim_number: Case ID
        
    Returns:
        dict with duration info or None if case not found
    """
    case = CIMCase.query.get(cim_number)
    if not case:
        return None
    
    now = datetime.utcnow()
    
    result = {
        'current_state': case.status,
        'current_substatus': case.substatus
    }
    
    if case.status_changed_at:
        result['state_duration_seconds'] = int((now - case.status_changed_at).total_seconds())
    
    if case.substatus_changed_at:
        result['substatus_duration_seconds'] = int((now - case.substatus_changed_at).total_seconds())
    
    return result


# =============================================================================
# STATE METADATA HELPERS (v1.8.0)
# =============================================================================

def get_state_metadata(state):
    """
    Get metadata for a state
    
    Args:
        state: State name (e.g., 'open', 'resolved')
        
    Returns:
        dict with state metadata or default if not found
    """
    return STATE_METADATA.get(state, {
        'icon': '❓',
        'badge': f'? {state.upper()}',
        'color': 'gray',
        'css_class': 'badge-state-unknown',
        'description': f'Unknown state: {state}'
    })


def get_substatus_metadata(substatus):
    """
    Get metadata for a substatus
    
    Args:
        substatus: Substatus name or None
        
    Returns:
        dict with substatus metadata or None
    """
    if not substatus:
        return None
    
    return SUBSTATUS_METADATA.get(substatus, {
        'icon': '❓',
        'badge': f'? {substatus.upper()}',
        'color': 'gray',
        'css_class': 'badge-substatus-unknown',
        'description': f'Unknown substatus: {substatus}'
    })


def get_available_transitions(cim_number):
    """
    Get all valid transitions for a case from its current state
    
    Args:
        cim_number: Case ID
        
    Returns:
        dict with current state info and available transitions, or None if case not found
    """
    case = CIMCase.query.get(cim_number)
    if not case:
        return None
    
    current_state = case.status
    current_substatus = case.substatus
    
    # Get available state transitions
    available_states = ALLOWED_STATE_TRANSITIONS.get(current_state, [])
    
    # Get available substatus transitions (only if state is OPEN)
    available_substatuses = []
    if current_state == 'open':
        available_substatuses = ALLOWED_SUBSTATUS_TRANSITIONS.get(current_substatus, [])
    
    # Build user-friendly action list
    available_actions = []
    
    # State transitions
    for target_state in available_states:
        action_meta = _get_action_metadata(current_state, target_state)
        available_actions.append({
            'action': action_meta['action'],
            'label': action_meta['label'],
            'icon': action_meta['icon'],
            'color': action_meta['color'],
            'target_state': target_state,
            'target_substatus': None,
            'requires_confirmation': action_meta['requires_confirmation']
        })
    
    # Substatus transitions (only for OPEN state)
    if current_state == 'open':
        for target_substatus in available_substatuses:
            action_meta = _get_substatus_action_metadata(current_substatus, target_substatus)
            available_actions.append({
                'action': action_meta['action'],
                'label': action_meta['label'],
                'icon': action_meta['icon'],
                'color': action_meta['color'],
                'target_state': current_state,
                'target_substatus': target_substatus,
                'requires_confirmation': False
            })
    
    result = {
        'current': {
            'state': current_state,
            'substatus': current_substatus,
            'state_metadata': get_state_metadata(current_state),
            'substatus_metadata': get_substatus_metadata(current_substatus)
        },
        'available_states': available_states,
        'available_substatuses': available_substatuses,
        'available_actions': available_actions,
        'linked_inc': case.linked_inc,
        'state_hint': _get_state_hint(case)
    }
    
    return result


def _get_action_metadata(from_state, to_state):
    """
    Get user-friendly metadata for state transition actions
    
    Returns:
        dict with action, label, icon, color, requires_confirmation
    """
    actions_map = {
        ('new', 'open'): {
            'action': 'take',
            'label': 'Take Case',
            'icon': '📋',
            'color': 'success',
            'requires_confirmation': False
        },
        ('new', 'hidden'): {
            'action': 'reject',
            'label': 'Reject',
            'icon': '🚫',
            'color': 'danger',
            'requires_confirmation': True
        },
        ('open', 'resolved'): {
            'action': 'resolve',
            'label': 'Resolve Case',
            'icon': '✅',
            'color': 'success',
            'requires_confirmation': False
        },
        ('open', 'hidden'): {
            'action': 'reject',
            'label': 'Reject',
            'icon': '🚫',
            'color': 'danger',
            'requires_confirmation': True
        },
        ('resolved', 'open'): {
            'action': 'reopen',
            'label': 'Reopen Case',
            'icon': '🔄',
            'color': 'warning',
            'requires_confirmation': True
        },
        ('resolved', 'closed'): {
            'action': 'close',
            'label': 'Close Case',
            'icon': '🔒',
            'color': 'secondary',
            'requires_confirmation': True
        }
    }
    
    return actions_map.get((from_state, to_state), {
        'action': f'{from_state}_to_{to_state}',
        'label': f'{from_state.title()} → {to_state.title()}',
        'icon': '➡️',
        'color': 'primary',
        'requires_confirmation': False
    })


def _get_substatus_action_metadata(from_substatus, to_substatus):
    """
    Get user-friendly metadata for substatus transition actions
    
    Returns:
        dict with action, label, icon, color
    """
    actions_map = {
        (None, 'in_progress'): {
            'action': 'start_work',
            'label': 'Start Working',
            'icon': '⚙️',
            'color': 'info'
        },
        ('in_progress', 'awaiting_reporter'): {
            'action': 'send_reply',
            'label': 'Send Reply',
            'icon': '📧',
            'color': 'primary'
        },
        ('in_progress', 'awaiting_analyst'): {
            'action': 'request_review',
            'label': 'Request Review',
            'icon': '🔔',
            'color': 'warning'
        },
        ('awaiting_reporter', 'awaiting_analyst'): {
            'action': 'reporter_replied',
            'label': 'Reporter Replied',
            'icon': '📨',
            'color': 'success'
        },
        ('awaiting_reporter', 'in_progress'): {
            'action': 'resume_work',
            'label': 'Resume Work',
            'icon': '▶️',
            'color': 'info'
        },
        ('awaiting_analyst', 'in_progress'): {
            'action': 'review_complete',
            'label': 'Resume Work',
            'icon': '✓',
            'color': 'info'
        },
        ('awaiting_analyst', 'awaiting_reporter'): {
            'action': 'need_more_info',
            'label': 'Need More Info',
            'icon': '❓',
            'color': 'warning'
        }
    }
    
    return actions_map.get((from_substatus, to_substatus), {
        'action': f'change_to_{to_substatus}',
        'label': f'Change to {to_substatus.replace("_", " ").title()}',
        'icon': '➡️',
        'color': 'primary'
    })


def _get_state_hint(case):
    """
    Get helpful hint text based on current state
    
    Args:
        case: CIMCase object
        
    Returns:
        str with hint text
    """
    state = case.status
    substatus = case.substatus
    
    hints = {
        'new': 'This case needs to be taken by an analyst.',
        'open': {
            'in_progress': 'Working on this case. Send reply when ready.',
            'awaiting_reporter': 'Waiting for reporter to respond to your message.',
            'awaiting_analyst': 'Reporter has replied - needs your attention!'
        },
        'resolved': 'Case is resolved. Will auto-reopen if reporter replies, or you can close it.',
        'closed': 'This case is closed and archived.',
        'hidden': 'This case has been rejected/hidden.'
    }
    
    if state == 'open' and isinstance(hints[state], dict):
        return hints[state].get(substatus, 'Case is open.')
    
    return hints.get(state, f'Case is in {state} state.')

