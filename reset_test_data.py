#!/usr/bin/env python3
"""
Reset Test Dataset - CSIRT Demo System
=======================================

This script resets the entire demo database to a clean state with fresh test data.
All CIM cases will be reset to NEW status with no owner.

Usage:
    python3 reset_test_data.py [OPTIONS]
    
Options:
    --keep-users        Keep existing users (don't reset user accounts)
    --keep-inc          Keep INC and INV data (only reset CIM cases)
    --force             Skip confirmation prompt
    --no-server-stop    Don't attempt to stop the server
    --port PORT         Server port to stop (default: 5002)
    
Examples:
    # Full reset (recommended)
    python3 reset_test_data.py
    
    # Reset only CIM cases, keep everything else
    python3 reset_test_data.py --keep-users --keep-inc
    
    # Force reset without confirmation
    python3 reset_test_data.py --force
    
    # Reset without stopping server (if running separately)
    python3 reset_test_data.py --no-server-stop

Features:
    • Stops running server automatically
    • Clears all CIM cases and correspondence
    • Regenerates fresh test data
    • Forces all cases to NEW/unassigned state
    • Restarts server automatically
    • Comprehensive status reporting

Author: CSIRT Demo System
Version: 1.7.6.7
"""

import sys
import os
import signal
import time
import subprocess
from datetime import datetime
from app import app, db
from models import (
    CIMCase, 
    CIMCorrespondence, 
    CIMStateHistory,
    User
)


def print_header():
    """Print script header"""
    print("=" * 80)
    print("🔄 Reset Test Dataset - CSIRT Demo System v1.7.6.7")
    print("=" * 80)


def print_status(message, icon="ℹ️"):
    """Print formatted status message"""
    print(f"{icon}  {message}")


def stop_server(port=5002, skip=False):
    """
    Stop the Flask server running on specified port
    
    Args:
        port: Port number (default: 5002)
        skip: Skip server stop if True
        
    Returns:
        bool: True if stopped or skipped, False if error
    """
    if skip:
        print_status("Skipping server stop (--no-server-stop)", "⏭️")
        return True
    
    print_status(f"Stopping server on port {port}...", "🛑")
    
    try:
        # Use lsof to find process on port
        result = subprocess.run(
            ['lsof', '-ti', f':{port}'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0 and result.stdout.strip():
            pid = result.stdout.strip()
            print_status(f"Found server process (PID: {pid})", "🔍")
            
            # Kill the process
            subprocess.run(
                ['kill', '-9', pid],
                timeout=5
            )
            
            print_status(f"Server stopped successfully", "✅")
            time.sleep(1)  # Give it a moment to release the port
            return True
        else:
            print_status(f"No server running on port {port}", "ℹ️")
            return True
            
    except subprocess.TimeoutExpired:
        print_status("Timeout while stopping server", "⚠️")
        return False
    except Exception as e:
        print_status(f"Error stopping server: {e}", "⚠️")
        return False


def get_database_stats():
    """Get current database statistics"""
    with app.app_context():
        stats = {
            'users': User.query.count(),
            'cim_cases': CIMCase.query.count(),
            'cim_correspondence': CIMCorrespondence.query.count(),
            'cim_state_history': CIMStateHistory.query.count(),
            'cim_new': CIMCase.query.filter_by(status='new').count(),
            'cim_open': CIMCase.query.filter_by(status='open').count(),
            'cim_assigned': CIMCase.query.filter(CIMCase.assigned_to.isnot(None)).count()
        }
    return stats


def print_database_stats(stats, title="Database Statistics"):
    """Print database statistics"""
    print("\n" + "─" * 80)
    print(f"📊 {title}")
    print("─" * 80)
    print(f"  Users:                {stats['users']}")
    print(f"  CIM Cases:            {stats['cim_cases']}")
    print(f"  CIM Correspondence:   {stats['cim_correspondence']}")
    print(f"  CIM State History:    {stats['cim_state_history']}")
    print(f"  CIM NEW status:       {stats['cim_new']}")
    print(f"  CIM OPEN status:      {stats['cim_open']}")
    print(f"  CIM Assigned:         {stats['cim_assigned']}")
    print("─" * 80)


def reset_cim_cases_only():
    """Reset only CIM cases to NEW/unassigned state"""
    with app.app_context():
        print_status("Resetting CIM cases to NEW/unassigned...", "🔄")
        
        # Clear correspondence and state history
        deleted_corr = CIMCorrespondence.query.delete()
        deleted_history = CIMStateHistory.query.delete()
        
        print_status(f"Deleted {deleted_corr} correspondence records", "🗑️")
        print_status(f"Deleted {deleted_history} state history records", "🗑️")
        
        # Reset all cases to NEW/unassigned
        cases = CIMCase.query.all()
        for case in cases:
            case.status = 'new'
            case.substatus = None
            case.assigned_to = None
            case.owner_name = None
            case.assigned_analyst = None
            case.assignment_date = None
            case.status_changed_at = datetime.utcnow()
            case.status_changed_by = None
            case.substatus_changed_at = None
            case.iteration_count = 0
            case.updated_at = datetime.utcnow()
        
        db.session.commit()
        print_status(f"Reset {len(cases)} cases to NEW/unassigned", "✅")
        
        return len(cases)


def reset_full_database():
    """Full database reset using demo_data.py"""
    print_status("Running full database reset...", "🔄")
    
    try:
        # Import demo_data module
        import demo_data
        
        # Clear all tables
        with app.app_context():
            print_status("Clearing all tables...", "🗑️")
            demo_data.clear_database()
            print_status("Tables recreated", "✅")
            
            # Generate demo data
            print_status("Generating demo data...", "📝")
            users = demo_data.generate_users()
            cases = demo_data.generate_cim_cases()
            incidents = demo_data.generate_incidents(cases)
            investigations = demo_data.generate_investigations(incidents)
            demo_data.generate_providers()
            
            print_status("Demo data generated", "✅")
            
        # Force CIM cases to NEW/unassigned
        reset_cim_cases_only()
        
        return True
        
    except Exception as e:
        print_status(f"Error during reset: {e}", "❌")
        import traceback
        traceback.print_exc()
        return False


def start_server(port=5002):
    """
    Start the Flask server
    
    Args:
        port: Port number (default: 5002)
        
    Returns:
        subprocess.Popen: Server process object
    """
    print_status(f"Starting server on port {port}...", "🚀")
    
    try:
        # Get script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        app_path = os.path.join(script_dir, 'app.py')
        
        # Start server in background
        process = subprocess.Popen(
            ['python3', app_path, '--host', '0.0.0.0', '--port', str(port)],
            cwd=script_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a moment for server to start
        time.sleep(2)
        
        # Check if process is still running
        if process.poll() is None:
            print_status(f"Server started successfully (PID: {process.pid})", "✅")
            print_status(f"URL: http://localhost:{port}", "🌐")
            return process
        else:
            stdout, stderr = process.communicate()
            print_status(f"Server failed to start", "❌")
            if stderr:
                print_status(f"Error: {stderr[:200]}", "⚠️")
            return None
            
    except Exception as e:
        print_status(f"Error starting server: {e}", "❌")
        return None


def confirm_reset(force=False):
    """
    Ask user to confirm reset
    
    Args:
        force: Skip confirmation if True
        
    Returns:
        bool: True if confirmed, False otherwise
    """
    if force:
        print_status("Skipping confirmation (--force)", "⏭️")
        return True
    
    print("\n" + "!" * 80)
    print("⚠️  WARNING: This will DELETE all case data and reset to fresh test data!")
    print("!" * 80)
    
    response = input("\nContinue with reset? (yes/no): ").strip().lower()
    
    if response in ['yes', 'y']:
        print_status("Reset confirmed", "✅")
        return True
    else:
        print_status("Reset cancelled", "❌")
        return False


def parse_arguments():
    """Parse command line arguments"""
    args = {
        'keep_users': '--keep-users' in sys.argv,
        'keep_inc': '--keep-inc' in sys.argv,
        'force': '--force' in sys.argv,
        'no_server_stop': '--no-server-stop' in sys.argv,
        'help': '-h' in sys.argv or '--help' in sys.argv,
        'port': 5002
    }
    
    # Parse port
    if '--port' in sys.argv:
        try:
            port_idx = sys.argv.index('--port')
            args['port'] = int(sys.argv[port_idx + 1])
        except (IndexError, ValueError):
            print_status("Invalid --port argument, using default 5002", "⚠️")
    
    return args


def main():
    """Main entry point"""
    print_header()
    
    # Parse arguments
    args = parse_arguments()
    
    # Show help
    if args['help']:
        print(__doc__)
        sys.exit(0)
    
    # Get initial stats
    print_status("Checking current database state...", "🔍")
    stats_before = get_database_stats()
    print_database_stats(stats_before, "Current State")
    
    # Confirm reset
    if not confirm_reset(args['force']):
        sys.exit(0)
    
    print("\n" + "=" * 80)
    print("🔄 Starting Reset Process...")
    print("=" * 80 + "\n")
    
    # Step 1: Stop server
    if not stop_server(args['port'], args['no_server_stop']):
        print_status("Failed to stop server, continuing anyway...", "⚠️")
    
    # Step 2: Reset database
    if args['keep_inc']:
        # Only reset CIM cases
        print_status("Partial reset: CIM cases only", "📝")
        reset_cim_cases_only()
    else:
        # Full reset
        print_status("Full reset: All data", "📝")
        if not reset_full_database():
            print_status("Reset failed!", "❌")
            sys.exit(1)
    
    # Get final stats
    stats_after = get_database_stats()
    print_database_stats(stats_after, "Final State")
    
    # Step 3: Start server
    if not args['no_server_stop']:
        print("\n" + "=" * 80)
        server_process = start_server(args['port'])
        
        if server_process:
            print("\n" + "=" * 80)
            print("✅ Reset Complete!")
            print("=" * 80)
            print(f"\n🎉 Success! Database reset with {stats_after['cim_cases']} fresh CIM cases")
            print(f"🌐 Server running at: http://localhost:{args['port']}")
            print(f"👤 Test users: john, alice, bob, mike (password: test123)")
            print(f"📋 All cases are: NEW / unassigned / ready for testing")
            print("\n" + "=" * 80)
        else:
            print_status("Server failed to start - please start manually", "⚠️")
    else:
        print("\n" + "=" * 80)
        print("✅ Reset Complete!")
        print("=" * 80)
        print(f"\n🎉 Success! Database reset with {stats_after['cim_cases']} fresh CIM cases")
        print(f"📋 All cases are: NEW / unassigned / ready for testing")
        print(f"\nℹ️  Start server manually with:")
        print(f"   python3 app.py --host 0.0.0.0 --port {args['port']}")
        print("\n" + "=" * 80)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Reset cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
