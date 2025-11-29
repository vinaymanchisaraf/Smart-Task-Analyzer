class TaskAnalyzer {
    constructor() {
        this.tasks = [];
        this.apiBase = 'http://localhost:8000/api/tasks';
        this.initializeEventListeners();
        this.loadSampleTasks();
    }

    initializeEventListeners() {
        document.getElementById('taskForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.addTaskFromForm();
        });

        document.getElementById('bulkAdd').addEventListener('click', () => {
            this.addBulkTasks();
        });

        document.getElementById('analyzeBtn').addEventListener('click', () => {
            this.analyzeTasks();
        });

        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearAllTasks();
        });
    }

    loadSampleTasks() {
        // Add some sample tasks for demonstration
        const sampleTasks = [
            {
                title: "Fix login bug",
                due_date: this.getDateString(2), // 2 days from now
                estimated_hours: 3,
                importance: 8,
                dependencies: []
            },
            {
                title: "Write documentation",
                due_date: this.getDateString(7), // 7 days from now
                estimated_hours: 8,
                importance: 6,
                dependencies: [1]
            },
            {
                title: "Update homepage",
                due_date: this.getDateString(1), // 1 day from now
                estimated_hours: 2,
                importance: 7,
                dependencies: []
            }
        ];

        this.tasks = sampleTasks.map((task, index) => ({
            id: index + 1,
            ...task
        }));

        this.renderTaskList();
    }

    getDateString(daysFromNow) {
        const date = new Date();
        date.setDate(date.getDate() + daysFromNow);
        return date.toISOString().split('T')[0];
    }

    addTaskFromForm() {
        const form = document.getElementById('taskForm');
        const formData = new FormData(form);

        const task = {
            id: this.tasks.length + 1,
            title: document.getElementById('title').value,
            due_date: document.getElementById('dueDate').value,
            estimated_hours: parseFloat(document.getElementById('estimatedHours').value),
            importance: parseInt(document.getElementById('importance').value),
            dependencies: this.parseDependencies(document.getElementById('dependencies').value)
        };

        this.tasks.push(task);
        this.renderTaskList();
        form.reset();
        
        // Set default due date to tomorrow
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        document.getElementById('dueDate').value = tomorrow.toISOString().split('T')[0];
    }

    parseDependencies(depsString) {
        if (!depsString.trim()) return [];
        return depsString.split(',').map(dep => parseInt(dep.trim())).filter(id => !isNaN(id));
    }

    addBulkTasks() {
        const bulkInput = document.getElementById('bulkInput').value;
        
        if (!bulkInput.trim()) {
            this.showError('Please enter JSON data for bulk tasks');
            return;
        }

        try {
            const newTasks = JSON.parse(bulkInput);
            if (!Array.isArray(newTasks)) {
                throw new Error('Input must be a JSON array');
            }

            const startId = this.tasks.length + 1;
            newTasks.forEach((task, index) => {
                this.tasks.push({
                    id: startId + index,
                    ...task
                });
            });

            this.renderTaskList();
            document.getElementById('bulkInput').value = '';
            this.hideError();
        } catch (error) {
            this.showError('Invalid JSON format: ' + error.message);
        }
    }

    async analyzeTasks() {
        if (this.tasks.length === 0) {
            this.showError('No tasks to analyze');
            return;
        }

        const strategy = document.getElementById('strategy').value;
        this.showLoading();

        try {
            const response = await fetch(`${this.apiBase}/analyze/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    tasks: this.tasks,
                    strategy: strategy
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            this.displayResults(data.tasks);
            this.hideError();
        } catch (error) {
            this.showError('Failed to analyze tasks: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    displayResults(tasks) {
        const taskList = document.getElementById('taskList');
        taskList.innerHTML = '';

        tasks.forEach(task => {
            const taskElement = this.createTaskElement(task);
            taskList.appendChild(taskElement);
        });
    }

    createTaskElement(task) {
        const taskDiv = document.createElement('div');
        taskDiv.className = `task-item ${this.getPriorityClass(task.priority_score)}`;

        const priorityText = this.getPriorityText(task.priority_score);
        
        taskDiv.innerHTML = `
            <div class="task-header">
                <span class="task-title">${task.title}</span>
                <span class="task-score">Score: ${task.priority_score}</span>
            </div>
            <div class="task-details">
                <div class="task-detail">
                    <span class="detail-label">Due Date:</span>
                    <span>${new Date(task.due_date).toLocaleDateString()}</span>
                </div>
                <div class="task-detail">
                    <span class="detail-label">Effort:</span>
                    <span>${task.estimated_hours}h</span>
                </div>
                <div class="task-detail">
                    <span class="detail-label">Importance:</span>
                    <span>${task.importance}/10</span>
                </div>
                <div class="task-detail">
                    <span class="detail-label">Dependencies:</span>
                    <span>${task.dependencies && task.dependencies.length > 0 ? task.dependencies.join(', ') : 'None'}</span>
                </div>
            </div>
            <div class="task-explanation">
                ${task.explanation || 'No explanation available'}
            </div>
        `;

        return taskDiv;
    }

    getPriorityClass(score) {
        if (score >= 0.7) return 'high-priority';
        if (score >= 0.4) return 'medium-priority';
        return 'low-priority';
    }

    getPriorityText(score) {
        if (score >= 0.7) return 'High Priority';
        if (score >= 0.4) return 'Medium Priority';
        return 'Low Priority';
    }

    renderTaskList() {
        // For the input section, show basic task list
        const taskList = document.getElementById('taskList');
        taskList.innerHTML = '';

        this.tasks.forEach(task => {
            const taskElement = this.createBasicTaskElement(task);
            taskList.appendChild(taskElement);
        });
    }

    createBasicTaskElement(task) {
        const taskDiv = document.createElement('div');
        taskDiv.className = 'task-item';
        
        taskDiv.innerHTML = `
            <div class="task-header">
                <span class="task-title">${task.title}</span>
                <span>ID: ${task.id}</span>
            </div>
            <div class="task-details">
                <div class="task-detail">
                    <span class="detail-label">Due:</span>
                    <span>${new Date(task.due_date).toLocaleDateString()}</span>
                </div>
                <div class="task-detail">
                    <span class="detail-label">Effort:</span>
                    <span>${task.estimated_hours}h</span>
                </div>
                <div class="task-detail">
                    <span class="detail-label">Importance:</span>
                    <span>${task.importance}/10</span>
                </div>
            </div>
        `;

        return taskDiv;
    }

    clearAllTasks() {
        if (confirm('Are you sure you want to clear all tasks?')) {
            this.tasks = [];
            this.renderTaskList();
            this.hideError();
        }
    }

    showLoading() {
        document.getElementById('loading').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading').classList.add('hidden');
    }

    showError(message) {
        const errorDiv = document.getElementById('error');
        errorDiv.textContent = message;
        errorDiv.classList.remove('hidden');
    }

    hideError() {
        document.getElementById('error').classList.add('hidden');
    }
}

// Initialize the application when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new TaskAnalyzer();
});