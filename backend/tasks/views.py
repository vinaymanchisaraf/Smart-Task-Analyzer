from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .scoring import TaskScorer
from datetime import date, timedelta

@api_view(['POST'])
def analyze_tasks(request):
    try:
        tasks = request.data.get('tasks', [])
        strategy = request.data.get('strategy', 'smart_balance')
        
        if not tasks:
            return Response(
                {"error": "No tasks provided"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        for task in tasks:
            if not all(key in task for key in ['title', 'due_date', 'estimated_hours', 'importance']):
                return Response(
                    {"error": "Missing required fields in one or more tasks"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        scorer = TaskScorer(strategy)
        analyzed_tasks = scorer.analyze_tasks(tasks)
        
        return Response({
            "strategy": strategy,
            "tasks": analyzed_tasks
        })
        
    except Exception as e:
        return Response(
            {"error": f"An error occurred: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def suggest_tasks(request):
    try:
        today = date.today()
        sample_tasks = [
            {
                "id": 1,
                "title": "Fix login bug",
                "due_date": str(today + timedelta(days=2)),
                "estimated_hours": 3,
                "importance": 8,
                "dependencies": []
            },
            {
                "id": 2,
                "title": "Write documentation",
                "due_date": str(today + timedelta(days=7)),
                "estimated_hours": 8,
                "importance": 6,
                "dependencies": [1]
            },
            {
                "id": 3,
                "title": "Update homepage",
                "due_date": str(today + timedelta(days=1)),
                "estimated_hours": 2,
                "importance": 7,
                "dependencies": []
            }
        ]
        
        scorer = TaskScorer()
        top_tasks = scorer.suggest_top_tasks(sample_tasks, 3)
        
        return Response({
            "suggested_tasks": top_tasks,
            "message": "Top 3 tasks recommended based on current priorities"
        })
        
    except Exception as e:
        return Response(
            {"error": f"An error occurred: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )