# Demo Data Generator for V1.7.5
"""
Generates realistic demo data for CSIRT platform v1.7.5
With proper status/substatus implementation:
- Main status: NEW, OPEN, CLOSED
- Substatus (OPEN only): in_progress, awaiting_reporter, awaiting_analyst
- Uses state_manager for proper transitions and history tracking

Run: python3 demo_data_v1_7_5.py
"""

from app import app, db
from models import *
from state_manager import take_case, change_case_state
from datetime import datetime, timedelta
import random


def clear_database():
    """Clear all data"""
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("✅ Database cleared and tables created")


def generate_users():
    """Generate demo users with different roles"""
    users_data = [
        {
            'username': 'jdoe',
            'full_name': 'John Doe',
            'role': 'analyst1',
            'email': 'john.doe@csirt.company.com',
            'login_password': 'demo123'
        },
        {
            'username': 'asmith',
            'full_name': 'Alice Smith',
            'role': 'analyst2',
            'email': 'alice.smith@csirt.company.com',
            'login_password': 'demo123'
        },
        {
            'username': 'mjohnson',
            'full_name': 'Mike Johnson',
            'role': 'analyst3',
            'email': 'mike.johnson@csirt.company.com',
            'login_password': 'demo123'
        },
        {
            'username': 'bwilson',
            'full_name': 'Bob Wilson',
            'role': 'analyst1',
            'email': 'bob.wilson@csirt.company.com',
            'login_password': 'demo123'
        },
        {
            'username': 'admin',
            'full_name': 'Admin User',
            'role': 'admin',
            'email': 'admin@csirt.company.com',
            'login_password': 'demo123'
        }
    ]
    
    for user_data in users_data:
        user = User(**user_data)
        db.session.add(user)
    
    db.session.commit()
    print(f"✅ Created {len(users_data)} users")
    return User.query.all()


def generate_cim_cases():
    """
    Generate sample CIM cases with v1.7.5 status structure
    
    Status distribution:
    - 30% NEW (unassigned, awaiting analyst attention)
    - 40% OPEN/in_progress (being actively worked)    - 20% OPEN/awaiting_reporter (waiting for external response)
    - 10% OPEN/awaiting_analyst (analyst needs to respond)
    """
    # Get users for assignment
    users = User.query.filter(User.role.in_(['analyst1', 'analyst2', 'analyst3'])).all()
    
    reporters = [
        ("John Smith", "john.smith@company.com"),
        ("Sarah Johnson", "sarah.j@company.com"),
        ("Mike Davis", "m.davis@company.com"),
        ("Emma Wilson", "e.wilson@company.com"),
        ("David Brown", "d.brown@company.com"),
        ("Lisa Anderson", "l.anderson@company.com"),
        ("Tom Richards", "t.richards@company.com"),
        ("Karen White", "k.white@company.com")
    ]
    
    subjects = [
        "Suspicious phishing email received",
        "Possible malware in email attachment",
        "Unusual account activity detected",
        "Credential harvesting attempt",
        "Data exfiltration suspicion",
        "Ransomware warning email",
        "Spam emails from internal account",
        "Password reset request - not me",
        "Suspicious login notification",
        "Fake invoice email received",
        "Unusual file download activity",
        "Account locked after failed logins",
        "Strange browser extension installed",
        "USB device security alert",
        "Network scan detected on my machine"
    ]
    
    cases = []
    case_counter = 4520
    
    # Generate 20 cases with different statuses
    for i in range(20):
        reporter = random.choice(reporters)
        
        # Create case in NEW status first
        case = CIMCase(
            cim_number=f"CIM-2025-{case_counter:05d}",
            reporter_email=reporter[1],
            reporter_name=reporter[0],
            subject=random.choice(subjects),
            initial_report=f"I'm reporting a security incident. {random.choice(['Please investigate urgently.', 'This seems suspicious.', 'I need help with this.'])}",
            status='new',  # Always start as NEW
            substatus=None,  # NEW has no substatus
            priority=random.choice(['low', 'medium', 'high', 'critical']),
            iteration_count=0,
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 10), hours=random.randint(0, 23)),
            assigned_to=None,  # NEW cases are unassigned
            owner_name=None,
            assigned_analyst=None,
            assignment_date=None
        )
        db.session.add(case)
        db.session.flush()  # Get the case into DB so state_manager can work with it
        
        # Add initial correspondence
        corr = CIMCorrespondence(
            cim_number=case.cim_number,
            seq_id=1,
            direction='inbound',
            from_address=case.reporter_email,
            to_address='csirt@company.com',
            subject=case.subject,
            body=case.initial_report,
            message_id=f"<reporter{i}@{reporter[1].split('@')[1]}>",
            timestamp=case.created_at
        )
        db.session.add(corr)
        db.session.flush()
        
        # Determine final status (30% NEW, 70% OPEN)
        status_roll = random.random()
        
        if status_roll < 0.30:
            # 30% Stay as NEW (unassigned)
            pass  # Already NEW
            
        else:
            # 70% Assign and move to OPEN
            assigned_user = random.choice(users)
            
            # Use state_manager to properly take the case
            success, result = take_case(
                cim_number=case.cim_number,
                analyst_username=assigned_user.username,
                analyst_name=assigned_user.full_name
            )
            
            if success:
                # Determine substatus for OPEN cases
                substatus_roll = random.random()
                
                if substatus_roll < 0.57:  # 40/70 = 0.57
                    # Keep as in_progress (default from take_case)
                    pass
                    
                elif substatus_roll < 0.86:  # (40+20)/70 = 0.86
                    # Change to awaiting_reporter
                    change_case_state(
                        cim_number=case.cim_number,
                        new_state='open',
                        new_substatus='awaiting_reporter',
                        changed_by=assigned_user.username,
                        transition_type='manual',
                        trigger='analyst_response',
                        reason_comment='Waiting for reporter clarification'
                    )
                    
                    # Add analyst response
                    corr2 = CIMCorrespondence(
                        cim_number=case.cim_number,
                        seq_id=2,
                        direction='outbound',
                        from_address='csirt@company.com',
                        to_address=case.reporter_email,
                        subject=f"Re: {case.subject}",
                        body="Thank you for your report. Can you provide more details?",
                        message_id=f"<csirt{i}-response@company.com>",
                        timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 5), hours=random.randint(0, 20))
                    )
                    db.session.add(corr2)
                    
                else:
                    # Change to awaiting_analyst
                    change_case_state(
                        cim_number=case.cim_number,
                        new_state='open',
                        new_substatus='awaiting_analyst',
                        changed_by='system',
                        transition_type='automatic',
                        trigger='reporter_response',
                        reason_comment='Reporter provided additional information'
                    )
                    
                    # Add reporter response
                    corr2 = CIMCorrespondence(
                        cim_number=case.cim_number,
                        seq_id=2,
                        direction='inbound',
                        from_address=case.reporter_email,
                        to_address='csirt@company.com',
                        subject=f"Re: {case.subject}",
                        body="Here are the additional details you requested...",
                        message_id=f"<reporter{i}-followup@{reporter[1].split('@')[1]}>",
                        timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, 48))
                    )
                    db.session.add(corr2)
        
        cases.append(case)
        case_counter += 1
    
    db.session.commit()
    print(f"✅ Created {len(cases)} CIM cases")
    
    # Print status distribution
    status_counts = {}
    for case in CIMCase.query.all():
        key = f"{case.status}/{case.substatus}" if case.substatus else case.status
        status_counts[key] = status_counts.get(key, 0) + 1
    
    print("   Status distribution:")
    for status, count in sorted(status_counts.items()):
        print(f"     {status}: {count}")
    
    return cases


def generate_incidents(cases):
    """Generate sample INC incidents"""
    # Get users for assignment
    users = User.query.filter(User.role.in_(['analyst2', 'analyst3'])).all()
    assigned_user = users[0].username if users else None
    user_name = users[0].full_name if users else 'Maria Smith'
    
    # Create phishing campaign incident
    inc1 = INCIncident(
        inc_number="INC-2025-0891",
        incident_type="phishing_campaign",
        title="Coordinated Phishing Campaign",
        description="Multiple reports of credential harvesting emails targeting employees",
        severity="high",
        priority="p1",
        status="in_progress",
        incident_commander=user_name,
        assigned_to=assigned_user,
        assignment_date=datetime.utcnow() - timedelta(days=2),
        created_at=datetime.utcnow() - timedelta(days=2),
        iocs_json={"domains": ["evil-phishing.com", "fake-login.net"], "ips": ["192.0.2.45", "198.51.100.23"]}
    )
    db.session.add(inc1)
    
    # Link first 4 CIM cases (only OPEN ones)
    linked_count = 0
    for case in cases[:8]:  # Check first 8 cases
        if case.status == 'open' and linked_count < 4:
            link = INCCIMLink(
                inc_number="INC-2025-0891",
                cim_number=case.cim_number,
                linked_by=user_name,
                link_reason="Part of coordinated phishing campaign",
                is_primary=(linked_count==0)
            )
            db.session.add(link)
            case.linked_inc = "INC-2025-0891"
            
            # Add timeline
            timeline = INCTimeline(
                inc_number="INC-2025-0891",
                entry_type="cim_event",
                description=f"Case {case.cim_number} linked to incident",
                actor=user_name,
                related_cim=case.cim_number,
                icon="🔗",
                timestamp=datetime.utcnow() - timedelta(days=2, hours=linked_count)
            )
            db.session.add(timeline)
            linked_count += 1
    
    inc1.linked_cim_count = linked_count
    
    # Add malware incident
    inc2 = INCIncident(
        inc_number="INC-2025-0892",
        incident_type="malware_outbreak",
        title="Ransomware Warning Detection",
        description="Suspicious ransomware indicators detected on endpoint",
        severity="critical",
        priority="p0",
        status="new",
        incident_commander=None,
        assigned_to=None,
        created_at=datetime.utcnow() - timedelta(hours=6),
        iocs_json={"file_hashes": ["a3f5d..."], "processes": ["encrypt.exe"]}
    )
    db.session.add(inc2)
    
    db.session.commit()
    print(f"✅ Created 2 INC incidents ({linked_count} cases linked to INC-2025-0891)")
    return [inc1, inc2]


def generate_investigations(incidents):
    """Generate sample INV investigations"""
    # Get users for assignment
    users = User.query.filter(User.role.in_(['analyst2', 'analyst3'])).all()
    assigned_user = users[1].username if len(users) > 1 else (users[0].username if users else None)
    user_name = users[1].full_name if len(users) > 1 else (users[0].full_name if users else 'Tom Jones')
    
    inv1 = INVInvestigation(
        inv_number="INV-2025-00234",
        action_type="abuse_report_takedown",
        title="Takedown: evil-phishing.com",
        description="Request hosting provider to remove phishing site",
        priority="critical",
        status="sent",
        target_asset="evil-phishing.com",
        target_asset_type="domain",
        target_ip="192.0.2.45",
        provider_name="CloudHost Inc",
        provider_contact="abuse@cloudhost.com",
        primary_incident="INC-2025-0891",
        assigned_to=assigned_user,
        assignment_date=datetime.utcnow() - timedelta(hours=6),
        created_at=datetime.utcnow() - timedelta(hours=6),
        sent_at=datetime.utcnow() - timedelta(hours=2)
    )
    db.session.add(inv1)
    
    # Link to incident
    link = INCINVLink(
        inc_number="INC-2025-0891",
        inv_number="INV-2025-00234",
        linked_by=user_name
    )
    db.session.add(link)
    
    # Add initial correspondence
    corr = INVCorrespondence(
        inv_number="INV-2025-00234",
        seq_id=1,
        direction="outbound",
        from_address="csirt@company.com",
        to_address="abuse@cloudhost.com",
        subject="[INV-2025-00234] Urgent: Phishing Site Takedown Request",
        body="We are requesting urgent takedown of a phishing site hosted on your infrastructure...",
        message_id="<inv00234-001@csirt.company.com>",
        timestamp=inv1.sent_at
    )
    db.session.add(corr)
    
    db.session.commit()
    print("✅ Created 1 INV investigation")
    return [inv1]


def generate_providers():
    """Generate provider database"""
    providers = [
        ("CloudHost Inc", "hosting_provider", "abuse@cloudhost.com", "US"),
        ("NameRegistrar Ltd", "registrar", "abuse@nameregistrar.com", "UK"),
        ("CERT-EU", "csirt", "cert@cert.europa.eu", "EU"),
        ("GlobalCloud Corp", "hosting_provider", "abuse@globalcloud.net", "SG"),
        ("FastDNS Services", "registrar", "abuse@fastdns.org", "NL"),
    ]
    
    for name, ptype, email, country in providers:
        provider = ProviderContact(
            provider_name=name,
            provider_type=ptype,
            abuse_email=email,
            country=country,
            investigations_count=random.randint(10, 150),
            successful_takedowns=random.randint(5, 120),
            avg_response_time_hours=random.uniform(2.0, 72.0),
            response_rate_percent=random.uniform(65.0, 98.0)
        )
        db.session.add(provider)
    
    db.session.commit()
    print(f"✅ Created {len(providers)} providers")


if __name__ == '__main__':
    with app.app_context():
        print("🚀 Generating v1.7.5 demo data...")
        print("   Features: Proper status/substatus, state history, realistic workflow\n")
        
        clear_database()
        users = generate_users()
        cases = generate_cim_cases()
        incidents = generate_incidents(cases)
        investigations = generate_investigations(incidents)
        generate_providers()
        
        print("\n✅ Demo data generation complete!")
        print(f"   Users: {User.query.count()}")
        print(f"   CIM cases: {CIMCase.query.count()}")
        print(f"   INC incidents: {INCIncident.query.count()}")
        print(f"   INV investigations: {INVInvestigation.query.count()}")
        print(f"   Providers: {ProviderContact.query.count()}")
        print(f"   State history entries: {CIMStateHistory.query.count()}")
        print("\n💡 Login with: jdoe / asmith / mjohnson / bwilson (password: demo123)")
