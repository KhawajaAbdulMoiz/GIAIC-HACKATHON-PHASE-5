'use client';

import { useState, useEffect, useCallback } from 'react';
import { apiClient } from '@/lib/api';
import { Task, Priority } from '@/lib/types';
import TaskItem from '@/components/tasks/task-item';
import TaskForm from '@/components/tasks/task-form';
import { Input } from '@/components/ui/input';

interface TaskListProps {
  userId: string;
}

const PRIORITY_OPTIONS: { value: Priority | ''; label: string }[] = [
  { value: '', label: 'All Priorities' },
  { value: 'urgent', label: 'Urgent' },
  { value: 'high', label: 'High' },
  { value: 'medium', label: 'Medium' },
  { value: 'low', label: 'Low' },
];

const SORT_OPTIONS = [
  { value: 'created_at', label: 'Created Date' },
  { value: 'due_date', label: 'Due Date' },
  { value: 'priority', label: 'Priority' },
  { value: 'title', label: 'Title' },
];

export default function TaskList({ userId }: TaskListProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Filter states
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'completed'>('all');
  const [priorityFilter, setPriorityFilter] = useState<Priority | ''>('');
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [showFilters, setShowFilters] = useState(false);

  // Fetch tasks with filters
  const fetchTasks = useCallback(async () => {
    try {
      setLoading(true);
      
      const filters: any = {};
      
      // Status filter
      if (statusFilter === 'active') {
        filters.status = 'pending';
      } else if (statusFilter === 'completed') {
        filters.status = 'completed';
      }
      
      // Priority filter
      if (priorityFilter) {
        filters.priority = priorityFilter;
      }
      
      // Search
      if (searchQuery.trim()) {
        filters.search = searchQuery.trim();
      }
      
      // Sort
      filters.sort_by = sortBy;
      filters.order = sortOrder;
      
      const tasksData = await apiClient.getTasks(filters);

      // Transform backend response to match frontend types
      const formattedTasks = (Array.isArray(tasksData) ? tasksData : []).map(task => ({
        id: String(task.id),
        title: task.title,
        description: task.description || '',
        completed: task.completed || task.status === 'completed' || false,
        user_id: task.user_id,
        priority: task.priority || 'medium',
        due_date: task.due_date || null,
        reminder_time: task.reminder_time || null,
        recurrence_rule: task.recurrence_rule || null,
        parent_task_id: task.parent_task_id || null,
        next_occurrence_id: task.next_occurrence_id || null,
        tags: task.tags || [],
        created_at: task.created_at,
        updated_at: task.updated_at,
      }));

      console.log('Tasks loaded:', formattedTasks.length);
      setTasks(formattedTasks);

    } catch (err: any) {
      setError(err.message || 'Failed to load tasks');
      console.error('Error fetching tasks:', err);
    } finally {
      setLoading(false);
    }
  }, [statusFilter, priorityFilter, searchQuery, sortBy, sortOrder]);

  // Fetch tasks on mount and when filters change
  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  // Debounced search
  useEffect(() => {
    const timer = setTimeout(() => {
      fetchTasks();
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  // Handler for when a task is updated
  const handleTaskUpdate = (updatedTask: Task) => {
    setTasks(prevTasks =>
      prevTasks.map(task => (task.id === updatedTask.id ? updatedTask : task))
    );
  };

  // Handler for when a task is deleted
  const handleTaskDelete = (taskId: string) => {
    setTasks(prevTasks => prevTasks.filter(task => task.id !== taskId));
  };

  // Handler for when a new task is created
  const handleTaskCreate = (newTask: Task) => {
    setTasks(prevTasks => [newTask, ...prevTasks]);
  };

  // Filter tasks locally for status (since backend might not support completed field)
  const filteredTasks = tasks.filter(task => {
    if (statusFilter === 'active') return !task.completed;
    if (statusFilter === 'completed') return task.completed;
    return true;
  });

  // Stats
  const totalTasks = tasks.length;
  const completedTasks = tasks.filter(t => t.completed).length;
  const urgentTasks = tasks.filter(t => t.priority === 'urgent' && !t.completed).length;
  const overdueTasks = tasks.filter(t => {
    if (!t.due_date || t.completed) return false;
    return new Date(t.due_date) < new Date();
  }).length;

  if (loading && tasks.length === 0) {
    return (
      <div className="space-y-4">
        {/* Skeleton for task form */}
        <div className="bg-gradient-to-r from-blue-500 to-cyan-500 rounded-2xl p-1 shadow-lg">
          <div className="bg-white rounded-xl p-6">
            <div className="h-6 bg-gray-200 rounded mb-4 skeleton"></div>
            <div className="space-y-3">
              <div className="h-10 bg-gray-200 rounded skeleton"></div>
              <div className="h-10 bg-gray-200 rounded skeleton"></div>
              <div className="h-10 bg-gray-200 rounded w-24 skeleton"></div>
            </div>
          </div>
        </div>

        {/* Skeleton for filters */}
        <div className="flex justify-between items-center">
          <div className="h-8 bg-gray-200 rounded w-32 skeleton"></div>
          <div className="flex space-x-2 bg-gray-100 p-1 rounded-lg">
            <div className="h-8 bg-white rounded-md w-12 skeleton"></div>
            <div className="h-8 bg-gray-200 rounded-md w-12 skeleton"></div>
            <div className="h-8 bg-gray-200 rounded-md w-16 skeleton"></div>
          </div>
        </div>

        {/* Skeleton for tasks */}
        {[1, 2, 3].map((i) => (
          <div key={i} className="glass rounded-xl p-4 border border-white/30">
            <div className="flex items-center justify-between mb-3">
              <div className="h-5 bg-gray-200 rounded w-48 skeleton"></div>
              <div className="h-6 w-6 bg-gray-200 rounded skeleton"></div>
            </div>
            <div className="h-4 bg-gray-200 rounded w-64 skeleton mb-2"></div>
            <div className="flex justify-between items-center">
              <div className="h-4 bg-gray-200 rounded w-20 skeleton"></div>
              <div className="flex space-x-2">
                <div className="h-8 bg-gray-200 rounded w-16 skeleton"></div>
                <div className="h-8 bg-gray-200 rounded w-16 skeleton"></div>
              </div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-destructive/15 text-destructive p-6 rounded-xl max-w-md mx-auto">
        <h3 className="font-medium">Error Loading Tasks</h3>
        <p className="mt-1 text-sm">{error}</p>
        <button
          onClick={() => fetchTasks()}
          className="mt-4 text-sm text-destructive underline hover:no-underline"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Task Form */}
      <div className="bg-gradient-to-r from-blue-500 to-cyan-500 rounded-2xl p-1 shadow-lg">
        <div className="bg-white rounded-xl p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Create New Task</h2>
          <TaskForm onTaskCreate={handleTaskCreate} />
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Total</p>
          <p className="text-2xl font-bold text-gray-900">{totalTasks}</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Completed</p>
          <p className="text-2xl font-bold text-green-500">{completedTasks}</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Urgent</p>
          <p className="text-2xl font-bold text-red-500">{urgentTasks}</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Overdue</p>
          <p className="text-2xl font-bold text-orange-500">{overdueTasks}</p>
        </div>
      </div>

      {/* Search and Filters */}
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 space-y-4">
        {/* Search Bar */}
        <div className="relative">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
          <Input
            type="text"
            placeholder="Search tasks..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10 py-3 text-gray-900 border-gray-200 focus:border-blue-500 focus:ring-blue-500"
          />
        </div>

        {/* Filter Toggle */}
        <div className="flex justify-between items-center">
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="text-blue-600 hover:text-blue-700 text-sm font-medium flex items-center gap-1"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-4 w-4"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"
              />
            </svg>
            {showFilters ? 'Hide Filters' : 'Show Filters'}
          </button>

          {/* Status Filter Tabs */}
          <div className="flex space-x-2 bg-gray-100 p-1 rounded-lg">
            <button
              className={`px-3 py-1 rounded-md text-sm font-medium transition-all ${
                statusFilter === 'all'
                  ? 'bg-white text-blue-600 shadow'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
              onClick={() => setStatusFilter('all')}
            >
              All
            </button>
            <button
              className={`px-3 py-1 rounded-md text-sm font-medium transition-all ${
                statusFilter === 'active'
                  ? 'bg-white text-blue-600 shadow'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
              onClick={() => setStatusFilter('active')}
            >
              Active
            </button>
            <button
              className={`px-3 py-1 rounded-md text-sm font-medium transition-all ${
                statusFilter === 'completed'
                  ? 'bg-white text-blue-600 shadow'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
              onClick={() => setStatusFilter('completed')}
            >
              Completed
            </button>
          </div>
        </div>

        {/* Advanced Filters */}
        {showFilters && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-gray-100">
            {/* Priority Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Priority</label>
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value as Priority | '')}
                className="w-full border border-gray-300 rounded-lg py-2 px-3 text-gray-900 focus:border-blue-500 focus:ring-blue-500"
              >
                {PRIORITY_OPTIONS.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Sort By */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Sort By</label>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="w-full border border-gray-300 rounded-lg py-2 px-3 text-gray-900 focus:border-blue-500 focus:ring-blue-500"
              >
                {SORT_OPTIONS.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Sort Order */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Order</label>
              <div className="flex gap-2">
                <button
                  onClick={() => setSortOrder('asc')}
                  className={`flex-1 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                    sortOrder === 'asc'
                      ? 'bg-blue-500 text-white'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  ↑ Ascending
                </button>
                <button
                  onClick={() => setSortOrder('desc')}
                  className={`flex-1 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                    sortOrder === 'desc'
                      ? 'bg-blue-500 text-white'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  ↓ Descending
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Task List Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-900">Your Tasks</h2>
        {loading && (
          <span className="text-sm text-gray-500 flex items-center gap-2">
            <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
            Refreshing...
          </span>
        )}
      </div>

      {/* Task Items */}
      <div className="space-y-4">
        {filteredTasks.length === 0 ? (
          <div className="text-center py-12 bg-gray-50 rounded-xl border-2 border-dashed border-gray-200">
            <div className="mx-auto h-12 w-12 text-gray-400">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                />
              </svg>
            </div>
            <h3 className="mt-4 text-lg font-medium text-gray-900">No tasks found</h3>
            <p className="mt-1 text-gray-500">
              {searchQuery
                ? 'Try adjusting your search or filters.'
                : statusFilter === 'completed'
                ? "You haven't completed any tasks yet."
                : statusFilter === 'active'
                ? 'You have no active tasks. Add one above!'
                : 'Get started by adding a new task.'}
            </p>
          </div>
        ) : (
          filteredTasks
            .filter(t => t?.id)
            .map(task => (
              <TaskItem
                key={task.id}
                task={task}
                onTaskUpdate={handleTaskUpdate}
                onTaskDelete={handleTaskDelete}
              />
            ))
        )}
      </div>

      {/* Summary Footer */}
      {tasks.length > 0 && (
        <div className="bg-white/80 backdrop-blur-sm rounded-xl p-4 text-center text-gray-600 border border-white/30">
          You have <span className="font-semibold text-blue-600">{tasks.length}</span> total tasks,
          <span className="font-semibold text-green-600"> {completedTasks} </span> completed
          {urgentTasks > 0 && (
            <>
              , <span className="font-semibold text-red-600">{urgentTasks}</span> urgent
            </>
          )}
          {overdueTasks > 0 && (
            <>
              , <span className="font-semibold text-orange-600">{overdueTasks}</span> overdue
            </>
          )}
        </div>
      )}
    </div>
  );
}
