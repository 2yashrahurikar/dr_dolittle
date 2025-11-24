"""
Generate Test Cases Script

This script generates random medical cases for testing purposes.
It uses the CaseGenerator utility to create realistic cases with proper schema.

Usage:
    python -m scripts.generate_test_cases --count 5 --specialty Surgery --difficulty Intermediate
    python -m scripts.generate_test_cases --count 10  # Random cases
"""
import asyncio
import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import connect_db, close_db
from app.utils.medical_prep.case_generator import CaseGenerator
from app.models.medical_prep.case import Specialty, DifficultyLevel


async def generate_cases(
    count: int = 5,
    specialty: str = None,
    difficulty: str = None,
    user_id: str = "system"
):
    """
    Generate random test cases.
    
    Args:
        count: Number of cases to generate
        specialty: Medical specialty (optional)
        difficulty: Difficulty level (optional)
        user_id: User ID for created_by field
    """
    print("=" * 60)
    print("Generating Test Cases")
    print("=" * 60)
    
    # Connect to database
    await connect_db()
    
    try:
        generator = CaseGenerator()
        
        print(f"\nGenerating {count} case(s)...")
        print(f"Specialty: {specialty or 'Random'}")
        print(f"Difficulty: {difficulty or 'Random'}")
        print()
        
        generated_cases = []
        
        for i in range(count):
            case = await generator.generate_and_save_case(
                specialty=specialty,
                difficulty=difficulty,
                user_id=user_id
            )
            
            generated_cases.append(case)
            
            print(f"  ✓ [{i+1}/{count}] Generated: {case.title}")
            print(f"      ID: {case.id}")
            print(f"      Specialty: {case.specialty.value}")
            print(f"      Difficulty: {case.difficulty.value}")
            print(f"      Phases: {len(case.phases)}")
            print()
        
        print("=" * 60)
        print(f"✅ Successfully generated {count} case(s)")
        print("=" * 60)
        print("\nGenerated Case IDs:")
        for case in generated_cases:
            print(f"  - {case.id}: {case.title}")
        
        return generated_cases
        
    except Exception as e:
        print(f"\n❌ Error generating cases: {e}")
        raise
    finally:
        await close_db()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Generate random medical test cases")
    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Number of cases to generate (default: 5)"
    )
    parser.add_argument(
        "--specialty",
        type=str,
        choices=[s.value for s in Specialty],
        default=None,
        help="Medical specialty (optional, default: random)"
    )
    parser.add_argument(
        "--difficulty",
        type=str,
        choices=[d.value for d in DifficultyLevel],
        default=None,
        help="Difficulty level (optional, default: random)"
    )
    parser.add_argument(
        "--user-id",
        type=str,
        default="system",
        help="User ID for created_by field (default: 'system')"
    )
    
    args = parser.parse_args()
    
    # Run async function
    asyncio.run(generate_cases(
        count=args.count,
        specialty=args.specialty,
        difficulty=args.difficulty,
        user_id=args.user_id
    ))


if __name__ == "__main__":
    main()

