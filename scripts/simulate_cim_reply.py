#!/usr/bin/env python3
"""
Simulate a reporter response for a CIM case.

This script inserts an inbound correspondence entry and runs the same
state-machine logic (`receive_email_from_reporter`) used by the web
application, so the case transitions off the `awaiting_reporter` state
exactly as it would when a real email arrives.

Usage:
    python3 scripts/simulate_cim_reply.py CIM-2025-04515 \
        --subject "Re: Update" \
        --body "Thanks, here is the information you requested."
"""

import argparse
import os
import sys
import textwrap
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import app, db  # noqa: E402
from models import CIMCase, CIMCorrespondence  # noqa: E402
try:
    from state_manager import receive_email_from_reporter  # type: ignore  # noqa: E402
except ImportError:
    receive_email_from_reporter = None  # noqa: E402


def simulate_reply(cim_number: str, subject: str, body: str) -> None:
    with app.app_context():
        case = CIMCase.query.get(cim_number)
        if not case:
            raise SystemExit(f"❌ CIM case {cim_number} not found.")

        now = datetime.utcnow()

        last_corr = case.correspondence.order_by(
            CIMCorrespondence.seq_id.desc()
        ).first()
        next_seq = (last_corr.seq_id + 1) if last_corr else 1
        message_id = f"<reply-{cim_number.lower()}-{next_seq:03d}@reporter.local>"

        corr = CIMCorrespondence(
            cim_number=cim_number,
            seq_id=next_seq,
            direction='inbound',
            from_address=case.reporter_email,
            to_address='csirt@company.com',
            subject=subject or f"Re: {case.subject}",
            body=body,
            message_id=message_id,
            timestamp=now
        )
        db.session.add(corr)

        case.iteration_count += 1
        case.updated_at = now

        if receive_email_from_reporter:
            success, result = receive_email_from_reporter(cim_number)
            if not success:
                db.session.rollback()
                raise SystemExit(f"❌ Failed to update case state: {result}")
        else:
            previous_state = case.status
            case.status = 'open'
            if hasattr(case, 'substatus'):
                try:
                    case.substatus = 'awaiting_analyst'
                except Exception:
                    pass
            print(f"ℹ️  Legacy tenant fallback: {previous_state} → {case.status}")

        if case.status == 'awaiting_reporter':
            case.status = 'open'
            if hasattr(case, 'substatus'):
                try:
                    case.substatus = 'awaiting_analyst'
                except Exception:
                    pass

        db.session.commit()

        print("✅ Inbound correspondence recorded.")
        print(f"   Message ID: {message_id}")
        print(f"   Seq ID    : {next_seq}")
        print(f"   Status    : {case.status}")
        print(f"   Substatus : {case.substatus}")


def main():
    parser = argparse.ArgumentParser(
        description="Simulate reporter reply for a CIM case.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(__doc__ or "")
    )
    parser.add_argument("cim_number", help="CIM case number (e.g. CIM-2025-04515)")
    parser.add_argument("--subject", default="", help="Reply subject line")
    parser.add_argument("--body", default="(auto-generated reply)", help="Reply body content")
    args = parser.parse_args()

    simulate_reply(args.cim_number, args.subject, args.body)


if __name__ == "__main__":
    main()
