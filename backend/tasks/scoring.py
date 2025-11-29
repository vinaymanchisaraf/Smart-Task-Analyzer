from datetime import date, timedelta
from typing import List, Dict

class TaskScorer:
    def __init__(self, strategy="smart_balance"):
        self.strategy = strategy
        self.weights = self._get_weights(strategy)
    
    def _get_weights(self, strategy):
        weights = {
            "smart_balance": {"urgency": 0.35, "importance": 0.30, "effort": 0.20, "dependencies": 0.15},
            "fastest_wins": {"urgency": 0.20, "importance": 0.20, "effort": 0.50, "dependencies": 0.10},
            "high_impact": {"urgency": 0.20, "importance": 0.60, "effort": 0.10, "dependencies": 0.10},
            "deadline_driven": {"urgency": 0.60, "importance": 0.20, "effort": 0.10, "dependencies": 0.10},
        }
        return weights.get(strategy, weights["smart_balance"])
    
    def calculate_urgency_score(self, due_date_str):
        try:
            due_date = date.fromisoformat(str(due_date_str))
            today = date.today()
            days_until_due = (due_date - today).days
            
            if days_until_due < 0:
                return 1.0
            elif days_until_due == 0:
                return 0.9
            elif days_until_due <= 1:
                return 0.8
            elif days_until_due <= 3:
                return 0.6
            elif days_until_due <= 7:
                return 0.4
            else:
                return max(0.1, 10.0 / days_until_due)
        except Exception as e:
            print(f"Date parsing error for '{due_date_str}': {e}")
            return 0.5
    
    def calculate_importance_score(self, importance):
        importance = int(importance)
        return importance / 10.0
    
    def calculate_effort_score(self, estimated_hours):
        estimated_hours = float(estimated_hours)
        
        if estimated_hours <= 1:
            return 1.0
        elif estimated_hours <= 4:
            return 0.7
        elif estimated_hours <= 8:
            return 0.4
        else:
            return max(0.1, 8.0 / estimated_hours)
    
    def calculate_dependency_score(self, dependencies, all_tasks):
        if not dependencies:
            return 0.5
        
        blocking_count = 0
        for task in all_tasks:
            if any(dep in dependencies for dep in task.get('dependencies', [])):
                blocking_count += 1
        
        total_tasks = len(all_tasks)
        if total_tasks == 0:
            return 0.5
        
        dependency_score = min(1.0, blocking_count / total_tasks * 2)
        return dependency_score
    
    def calculate_score(self, task, all_tasks):
        weights = self.weights
        
        urgency_score = self.calculate_urgency_score(task['due_date'])
        importance_score = self.calculate_importance_score(task['importance'])
        effort_score = self.calculate_effort_score(task['estimated_hours'])
        dependency_score = self.calculate_dependency_score(task.get('dependencies', []), all_tasks)
        
        total_score = (
            urgency_score * weights['urgency'] +
            importance_score * weights['importance'] +
            effort_score * weights['effort'] +
            dependency_score * weights['dependencies']
        )
        
        explanation_parts = []
        if urgency_score > 0.7:
            explanation_parts.append("high urgency")
        if importance_score > 0.7:
            explanation_parts.append("high importance")
        if effort_score > 0.7:
            explanation_parts.append("quick win")
        if dependency_score > 0.7:
            explanation_parts.append("blocks other tasks")
        
        explanation = f"Prioritized due to {', '.join(explanation_parts)}" if explanation_parts else "Moderate priority across all factors"
        
        return round(total_score, 3), explanation
    
    def analyze_tasks(self, tasks, strategy=None):
        if strategy and strategy != self.strategy:
            self.strategy = strategy
            self.weights = self._get_weights(strategy)
        
        scored_tasks = []
        for task in tasks:
            try:
                score, explanation = self.calculate_score(task, tasks)
                task['priority_score'] = score
                task['explanation'] = explanation
                scored_tasks.append(task)
            except Exception as e:
                print(f"Error scoring task {task.get('title', 'Unknown')}: {e}")
                task['priority_score'] = 0.1
                task['explanation'] = "Error in scoring - assigned default priority"
                scored_tasks.append(task)
        
        scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        return scored_tasks
    
    def suggest_top_tasks(self, tasks, count=3):
        analyzed_tasks = self.analyze_tasks(tasks)
        return analyzed_tasks[:count]

def detect_circular_dependencies(self, tasks):
    """Simple circular dependency detection"""
    visited = set()
    
    def has_cycle(task_id, path=None):
        if path is None:
            path = set()
        
        if task_id in path:
            return True
        
        path.add(task_id)
        task = next((t for t in tasks if t.get('id') == task_id), None)
        
        if task:
            for dep_id in task.get('dependencies', []):
                if has_cycle(dep_id, path.copy()):
                    return True
        
        return False
    
    circular = []
    for task in tasks:
        task_id = task.get('id')
        if task_id not in visited and has_cycle(task_id):
            circular.append(task_id)
            visited.add(task_id)
    
    return circular

# Also update the calculate_urgency_score method to accept optional today parameter
def calculate_urgency_score(self, due_date_str, today=None):
    try:
        due_date = date.fromisoformat(str(due_date_str))
        if today is None:
            today = date.today()
        else:
            today = date.fromisoformat(str(today))
            
        days_until_due = (due_date - today).days
        
        if days_until_due < 0:
            return 1.0
        elif days_until_due == 0:
            return 0.9
        elif days_until_due <= 1:
            return 0.8
        elif days_until_due <= 3:
            return 0.6
        elif days_until_due <= 7:
            return 0.4
        else:
            return max(0.1, 10.0 / days_until_due)
    except Exception as e:
        print(f"Date parsing error for '{due_date_str}': {e}")
        return 0.5