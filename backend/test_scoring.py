import os
import django
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
django.setup()

from tasks.scoring import TaskScorer
from datetime import date, timedelta

def test_scoring():
    print("Testing task scoring...")
    
    today = date.today()
    sample_tasks = [
        {
            "id": 1,
            "title": "Test Task 1",
            "due_date": str(today + timedelta(days=1)),
            "estimated_hours": 2,
            "importance": 8,
            "dependencies": []
        }
    ]
    
    try:
        scorer = TaskScorer()
        result = scorer.analyze_tasks(sample_tasks)
        print("✓ Scoring test passed!")
        print(f"Result: {result}")
        return True
    except Exception as e:
        print(f"✗ Scoring test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False

if __name__ == "__main__":
    test_scoring()