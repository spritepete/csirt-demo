#!/usr/bin/env python3
"""
Simulate Reporter Reply - Test Script
======================================

This script simulates a reporter replying to a case in "OPEN / Awaiting Reporter" state.
It will automatically transition the case to "OPEN / Awaiting Analyst".

Usage:
    python3 simulated_reply.py [CIM_NUMBER]
    
Examples:
    # Simulate reply to specific case
    python3 simulated_reply.py CIM-2025-04505
    
    # Simulate reply to all cases awaiting reporter
    python3 simulated_reply.py --all
    
    # Interactive mode (prompts for case selection)
    python3 simulated_reply.py

Author: CSIRT Demo System
Version: 1.7.6.7
"""

import sys
from datetime import datetime
from app import app, db
from models import CIMCase, CIMCorrespondence, User
from state_manager import receive_email_from_reporter


def list_awaiting_reporter_cases():
    """List all cases currently awaiting reporter response"""
    with app.app_context():
        cases = CIMCase.query.filter(
            CIMCase.status == 'open',
            CIMCase.substatus == 'awaiting_reporter'
        ).order_by(CIMCase.cim_number).all()
        
        if not cases:
            print("❌ No cases found in 'OPEN / Awaiting Reporter' state")
            return []
        
        print(f"\n📋 Found {len(cases)} case(s) awaiting reporter response:\n")
        print(f"{'#':<4} {'CIM Number':<20} {'Subject':<50} {'Owner':<20}")
        print("=" * 95)
        
        for idx, case in enumerate(cases, 1):
            subject = case.subject[:47] + '...' if len(case.subject) > 50 else case.subject
            owner = case.owner_name or 'nobody'
            print(f"{idx:<4} {case.cim_number:<20} {subject:<50} {owner:<20}")
        
        return cases


def simulate_reporter_reply(cim_number, reply_body=None, subject_override=None):
    """
    Simulate an inbound email from reporter
    
    Args:
        cim_number: Case number to reply to
        reply_body: Optional custom reply text
        subject_override: Optional custom subject
        
    Returns:
        (success: bool, message: str)
    """
    with app.app_context():
        # Get the case
        case = CIMCase.query.get(cim_number)
        if not case:
            return False, f"❌ Case {cim_number} not found"
        
        # Verify case is awaiting reporter
        if case.status != 'open' or case.substatus != 'awaiting_reporter':
            current_state = f"{case.status}/{case.substatus or 'none'}"
            return False, f"❌ Case is not awaiting reporter response (current: {current_state})"
        
        # Get reporter email
        if not case.reporter_email:
            return False, f"❌ Case has no reporter email address"
        
        # Get next sequence number
        last_corr = case.correspondence.order_by(
            CIMCorrespondence.seq_id.desc()
        ).first()
        next_seq = (last_corr.seq_id + 1) if last_corr else 1
        
        # Generate message ID
        case_num = cim_number.split('-')[-1]
        message_id = f"<reporter-reply-{case_num}-{next_seq:03d}@reporter.com>"
        
        # Default reply body
        if not reply_body:
            reply_body = f"Thank you for your email. Here is my response to the case.\n\nBest regards,\n{case.reporter_email.split('@')[0]}"
        
        # Default subject
        if not subject_override:
            subject_override = f"Re: {case.subject}"
        
        print(f"\n📧 Simulating inbound email from reporter...")
        print(f"   From: {case.reporter_email}")
        print(f"   To: csirt@company.com")
        print(f"   Subject: {subject_override}")
        print(f"   Message ID: {message_id}")
        
        # Create inbound correspondence
        corr = CIMCorrespondence(
            cim_number=cim_number,
            seq_id=next_seq,
            direction='inbound',
            from_address=case.reporter_email,
            to_address='csirt@company.com',
            subject=subject_override,
            body=reply_body,
            message_id=message_id,
            timestamp=datetime.utcnow()
        )
        db.session.add(corr)
        
        # Update case iteration
        case.iteration_count += 1
        case.updated_at = datetime.utcnow()
        
        # Trigger state transition (awaiting_reporter → awaiting_analyst)
        print(f"\n🔄 Triggering state transition...")
        success, result = receive_email_from_reporter(cim_number)
        
        if not success:
            db.session.rollback()
            return False, f"❌ State transition failed: {result}"
        
        # Commit changes
        db.session.commit()
        
        # Get updated case state
        case = CIMCase.query.get(cim_number)
        new_state = f"{case.status} / {case.substatus or 'none'}"
        
        return True, f"✅ Reporter reply simulated successfully!\n   State: awaiting_reporter → {case.substatus}\n   New state: {new_state}"


def simulate_all():
    """Simulate replies for all cases awaiting reporter"""
    cases = list_awaiting_reporter_cases()
    
    if not cases:
        return
    
    print(f"\n⚠️  About to simulate replies for {len(cases)} case(s)")
    confirm = input("Continue? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("❌ Cancelled")
        return
    
    print("\n" + "="*80)
    success_count = 0
    fail_count = 0
    
    for case in cases:
        print(f"\n📧 Processing {case.cim_number}...")
        success, message = simulate_reporter_reply(case.cim_number)
        print(message)
        
        if success:
            success_count += 1
        else:
            fail_count += 1
    
    print("\n" + "="*80)
    print(f"\n📊 Summary:")
    print(f"   ✅ Success: {success_count}")
    print(f"   ❌ Failed: {fail_count}")
    print(f"   📋 Total: {len(cases)}")


def interactive_mode():
    """Interactive mode - select a case to reply to"""
    cases = list_awaiting_reporter_cases()
    
    if not cases:
        return
    
    print("\n" + "="*80)
    print("\nSelect a case to simulate reply:")
    print("  • Enter case number (1-{})".format(len(cases)))
    print("  • Enter 'all' to simulate replies for all cases")
    print("  • Enter 'q' to quit")
    
    choice = input("\nYour choice: ").strip().lower()
    
    if choice == 'q':
        print("❌ Cancelled")
        return
    
    if choice == 'all':
        simulate_all()
        return
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(cases):
            case = cases[idx]
            print(f"\n📧 Simulating reply for {case.cim_number}...")
            
            # Ask for custom message (optional)
            print("\nEnter custom reply message (or press Enter for default):")
            custom_body = input().strip()
            
            success, message = simulate_reporter_reply(
                case.cim_number,
                reply_body=custom_body if custom_body else None
            )
            print("\n" + message)
        else:
            print(f"❌ Invalid selection. Choose 1-{len(cases)}")
    except ValueError:
        print("❌ Invalid input. Enter a number, 'all', or 'q'")


def main():
    """Main entry point"""
    print("="*80)
    print("🔄 Simulate Reporter Reply - CSIRT Demo System v1.7.6.7")
    print("="*80)
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        
        if arg == '--all':
            # Simulate all
            simulate_all()
        elif arg.startswith('CIM-'):
            # Simulate specific case
            success, message = simulate_reporter_reply(arg)
            print("\n" + message)
        elif arg in ['-h', '--help']:
            print(__doc__)
        else:
            print(f"❌ Invalid argument: {arg}")
            print("Usage: python3 simulated_reply.py [CIM_NUMBER | --all]")
            sys.exit(1)
    else:
        # Interactive mode
        interactive_mode()
    
    print("\n" + "="*80)


if __name__ == '__main__':
    main()
