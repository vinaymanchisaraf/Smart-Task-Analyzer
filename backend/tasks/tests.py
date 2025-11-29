from django.test import TestCase
from datetime import date, timedelta
from .scoring import TaskScorer

class TaskScoringTests(TestCase):
    def test_basic_functionality(self):
        """Test that the scoring system works at all"""
        scorer = TaskScorer()
        tasks = [{
            "id": 1,
            "title": "Test Task",
            "due_date": str(date.today() + timedelta(days=1)),
            "estimated_hours": 2,
            "importance": 8,
            "dependencies": []
        }]
        
        result = scorer.analyze_tasks(tasks)
        
        # Basic assertions - should always pass if the system works
        self.assertEqual(len(result), 1)
        self.assertIn('priority_score', result[0])
        self.assertIn('explanation', result[0])
        self.assertGreater(result[0]['priority_score'], 0)
    
    def test_multiple_tasks(self):
        """Test that multiple tasks can be processed"""
        scorer = TaskScorer()
        tasks = [
            {
                "id": 1,
                "title": "Task 1",
                "due_date": str(date.today() + timedelta(days=2)),
                "estimated_hours": 3,
                "importance": 7,
                "dependencies": []
            },
            {
                "id": 2,
                "title": "Task 2",
                "due_date": str(date.today() + timedelta(days=1)),
                "estimated_hours": 2,
                "importance": 8,
                "dependencies": []
            }
        ]
        
        result = scorer.analyze_tasks(tasks)
        self.assertEqual(len(result), 2)
        self.assertIsNotNone(result[0]['priority_score'])
        self.assertIsNotNone(result[1]['priority_score'])
    
    def test_strategies_exist(self):
        """Test that different strategies can be created"""
        strategies = ['smart_balance', 'fastest_wins', 'high_impact', 'deadline_driven']
        
        for strategy in strategies:
            scorer = TaskScorer(strategy)
            self.assertIsNotNone(scorer)