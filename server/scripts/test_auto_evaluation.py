"""
Test Auto-Evaluation Script

This script tests the auto-evaluation feature by:
1. Starting a session
2. Sending messages
3. Completing the session
4. Polling evaluation status
5. Retrieving results

Usage:
    python -m scripts.test_auto_evaluation --case-id <case_id> --user-id <user_id>
"""
import asyncio
import argparse
import sys
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import connect_db, close_db
from app.services.medical_prep.session_service import SessionService
from app.services.medical_prep.case_service import CaseService
from app.adapters.dialogue_service_adapter import DialogueServiceAdapter
from app.models.user import User
from app.models.medical_prep.session import EvaluationStatus


async def test_auto_evaluation(
    case_id: str,
    user_id: str,
    num_messages: int = 3
):
    """
    Test auto-evaluation feature.
    
    Args:
        case_id: Case ID to test with
        user_id: User ID for testing
        num_messages: Number of messages to send
    """
    print("=" * 60)
    print("Testing Auto-Evaluation Feature")
    print("=" * 60)
    
    await connect_db()
    
    try:
        # Create test user
        from app.core.database import get_database
        db = get_database()
        user_doc = await db.users.find_one({"_id": user_id})
        if not user_doc:
            print(f"❌ User {user_id} not found")
            return
        
        user = User.from_dict(user_doc)
        
        # Get case
        case = await CaseService.get_case(case_id, user)
        if not case:
            print(f"❌ Case {case_id} not found")
            return
        
        print(f"\n📋 Case: {case.title}")
        print(f"👤 User: {user.email}")
        print()
        
        # Step 1: Start session
        print("Step 1: Starting session...")
        session = await SessionService.start_session(case_id, user)
        print(f"  ✅ Session started: {session.id}")
        print()
        
        # Step 2: Send messages
        print(f"Step 2: Sending {num_messages} message(s)...")
        dialogue_service = DialogueServiceAdapter()
        
        messages = [
            "I'd like to see the physical exam findings",
            "Can I see the lab results?",
            "What imaging studies are available?"
        ]
        
        for i, message in enumerate(messages[:num_messages], 1):
            print(f"  [{i}/{num_messages}] Sending: '{message}'")
            result = await dialogue_service.process_message(
                session=session,
                case=case,
                candidate_message=message,
                user=user
            )
            print(f"      ✅ Response received")
            
            # Refresh session
            session = await SessionService.get_session(session.id, user)
        
        print()
        
        # Step 3: Complete session
        print("Step 3: Completing session...")
        session = await SessionService.complete_session(session.id, user)
        print(f"  ✅ Session completed")
        print(f"  📊 Status: {session.status.value}")
        print(f"  📊 Evaluation Status: {session.evaluation_status.value}")
        print()
        
        # Step 4: Poll evaluation status
        print("Step 4: Polling evaluation status...")
        max_polls = 30  # Poll for up to 60 seconds (2 second intervals)
        poll_count = 0
        
        while poll_count < max_polls:
            session = await SessionService.get_session(session.id, user)
            status = session.evaluation_status
            
            print(f"  [{poll_count + 1}] Status: {status.value}")
            
            if status == EvaluationStatus.COMPLETED:
                print(f"  ✅ Evaluation completed!")
                print(f"  📄 Score Report ID: {session.score_report_id}")
                break
            elif status == EvaluationStatus.FAILED:
                print(f"  ❌ Evaluation failed!")
                break
            
            await asyncio.sleep(2)  # Poll every 2 seconds
            poll_count += 1
        
        if poll_count >= max_polls:
            print(f"  ⚠️  Timeout: Evaluation still in progress after {max_polls * 2} seconds")
        
        print()
        
        # Step 5: Get results
        if session.evaluation_status == EvaluationStatus.COMPLETED and session.score_report_id:
            print("Step 5: Retrieving score report...")
            from app.core.database import get_database
            db = get_database()
            report_doc = await db.score_reports.find_one({"_id": session.score_report_id})
            
            if report_doc:
                print(f"  ✅ Score report retrieved")
                print(f"  📊 Overall Score: {report_doc.get('overall_score', 'N/A')}")
                print(f"  📊 Domain Scores: {report_doc.get('by_domain', {})}")
            else:
                print(f"  ❌ Score report not found")
        
        print()
        print("=" * 60)
        print("✅ Test Complete")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await close_db()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Test auto-evaluation feature")
    parser.add_argument(
        "--case-id",
        type=str,
        required=True,
        help="Case ID to test with"
    )
    parser.add_argument(
        "--user-id",
        type=str,
        required=True,
        help="User ID for testing"
    )
    parser.add_argument(
        "--num-messages",
        type=int,
        default=3,
        help="Number of messages to send (default: 3)"
    )
    
    args = parser.parse_args()
    
    asyncio.run(test_auto_evaluation(
        case_id=args.case_id,
        user_id=args.user_id,
        num_messages=args.num_messages
    ))


if __name__ == "__main__":
    main()

