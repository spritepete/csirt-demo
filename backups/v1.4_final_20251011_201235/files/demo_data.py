# Demo Data Generator
"""
Generates realistic demo data for CSIRT platform
Run: python3 demo_data.py
"""

from app import app, db
from models import *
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
    """Generate sample CIM cases"""
    # Get users for assignment
    users = User.query.filter(User.role.in_(['analyst1', 'analyst2', 'analyst3'])).all()
    usernames = [u.username for u in users]
    
    reporters = [
        ("John Smith", "john.smith@company.com"),
        ("Sarah Johnson", "sarah.j@company.com"),
        ("Mike Davis", "m.davis@company.com"),
        ("Emma Wilson", "e.wilson@company.com"),
        ("David Brown", "d.brown@company.com"),
        ("Lisa Anderson", "l.anderson@company.com")
    ]
    
    subjects = [
        "Suspicious phishing email received",
        "Possible malware in email attachment",
        "Unusual account activity detected",
        "Credential harvesting attempt",
        "Data exfiltration suspicion",
        "Ransomware warning email"
    ]
    
    cases = []
    for i in range(10):
        reporter = random.choice(reporters)
        # Assign to user or leave unassigned (70% assigned, 30% unassigned)
        assigned_user = random.choice(usernames + [None, None, None]) if usernames else None
        
        case = CIMCase(
            cim_number=f"CIM-2025-{4500+i:05d}",
            reporter_email=reporter[1],
            reporter_name=reporter[0],
            subject=random.choice(subjects),
            initial_report=f"Initial report about security incident #{i+1}",
            status=random.choice(['new', 'open', 'awaiting_reporter', 'awaiting_analyst']),
            priority=random.choice(['low', 'medium', 'high']),
            iteration_count=random.randint(0, 3),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 7)),
            assigned_analyst=random.choice(['Maria Smith', 'Tom Jones', None]),
            assigned_to=assigned_user,
            assignment_date=datetime.utcnow() - timedelta(days=random.randint(0, 5)) if assigned_user else None
        )
        db.session.add(case)
        cases.append(case)
        
        # Add initial correspondence
        corr = CIMCorrespondence(
            cim_number=case.cim_number,
            seq_id=1,
            direction='inbound',
            from_address=case.reporter_email,
            to_address='csirt@company.com',
            subject=case.subject,
            body=case.initial_report,
            message_id=f"<reporter{i}@company.com>",
            timestamp=case.created_at
        )
        db.session.add(corr)
    
    db.session.commit()
    print(f"✅ Created {len(cases)} CIM cases")
    return cases


def generate_incidents(cases):
    """Generate sample INC incidents"""
    # Get users for assignment
    users = User.query.filter(User.role.in_(['analyst2', 'analyst3'])).all()
    assigned_user = users[0].username if users else None
    
    # Create phishing campaign incident
    inc1 = INCIncident(
        inc_number="INC-2025-0891",
        incident_type="phishing_campaign",
        title="Coordinated Phishing Campaign",
        description="Multiple reports of credential harvesting emails",
        severity="high",
        priority="p1",
        status="in_progress",
        incident_commander="Maria Smith",
        assigned_to=assigned_user,
        assignment_date=datetime.utcnow() - timedelta(days=2),
        created_at=datetime.utcnow() - timedelta(days=2),
        iocs_json={"domains": ["evil-phishing.com"], "ips": ["192.0.2.45"]}
    )
    db.session.add(inc1)
    
    # Link first 3 CIM cases
    for i in range(3):
        link = INCCIMLink(
            inc_number="INC-2025-0891",
            cim_number=cases[i].cim_number,
            linked_by="Maria Smith",
            link_reason="Part of coordinated phishing campaign",
            is_primary=(i==0)
        )
        db.session.add(link)
        cases[i].linked_inc = "INC-2025-0891"
        cases[i].status = "escalated_to_inc"
        
        # Add timeline
        timeline = INCTimeline(
            inc_number="INC-2025-0891",
            entry_type="cim_event",
            description=f"Case {cases[i].cim_number} linked",
            actor="Maria Smith",
            related_cim=cases[i].cim_number,
            icon="🔗",
            timestamp=datetime.utcnow() - timedelta(days=2, hours=i)
        )
        db.session.add(timeline)
    
    inc1.linked_cim_count = 3
    
    db.session.commit()
    print("✅ Created INC incident with linked cases")
    return [inc1]


def generate_investigations(incidents):
    """Generate sample INV investigations"""
    # Get users for assignment
    users = User.query.filter(User.role.in_(['analyst2', 'analyst3'])).all()
    assigned_user = users[1].username if len(users) > 1 else (users[0].username if users else None)
    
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
        linked_by="Maria Smith"
    )
    db.session.add(link)
    
    # Add initial correspondence
    corr = INVCorrespondence(
        inv_number="INV-2025-00234",
        seq_id=1,
        direction="outbound",
        from_address="csirt@company.com",
        to_address="abuse@cloudhost.com",
        subject="[INV-2025-00234] Urgent: Phishing Site Takedown",
        body="Request to remove phishing content...",
        message_id="<inv00234-001@csirt.company.com>",
        timestamp=inv1.sent_at
    )
    db.session.add(corr)
    
    db.session.commit()
    print("✅ Created INV investigation")
    return [inv1]


def generate_providers():
    """Generate provider database"""
    providers = [
        ("CloudHost Inc", "hosting_provider", "abuse@cloudhost.com", "US"),
        ("NameRegistrar Ltd", "registrar", "abuse@nameregistrar.com", "UK"),
        ("CERT-EU", "csirt", "cert@cert.europa.eu", "EU"),
    ]
    
    for name, ptype, email, country in providers:
        provider = ProviderContact(
            provider_name=name,
            provider_type=ptype,
            abuse_email=email,
            country=country,
            investigations_count=random.randint(10, 100),
            successful_takedowns=random.randint(5, 90),
            avg_response_time_hours=random.uniform(2.0, 48.0),
            response_rate_percent=random.uniform(75.0, 98.0)
        )
        db.session.add(provider)
    
    db.session.commit()
    print(f"✅ Created {len(providers)} providers")


if __name__ == '__main__':
    with app.app_context():
        print("🚀 Generating demo data...")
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
