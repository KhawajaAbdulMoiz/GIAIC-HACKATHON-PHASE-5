'use client';

import { useState } from 'react';
import { apiClient } from '@/lib/api';
import { Task, Priority, RecurrenceFrequency } from '@/lib/types';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import toast from 'react-hot-toast';

interface TaskItemProps {
  task: Task;
  onTaskUpdate: (task: Task) => void;
  onTaskDelete: (taskId: string) => void;
}

const PRIORITY_COLORS: Record<Priority, { bg: string; text: string; border: string }> = {
  low: { bg: 'bg-gray-100', text: 'text-gray-600', border: 'border-gray-300' },
  medium: { bg: 'bg-blue-100', text: 'text-blue-600', border: 'border-blue-400' },
  high: { bg: 'bg-orange-100', text: 'text-orange-600', border: 'border-orange-400' },
  urgent: { bg: 'bg-red-100', text: 'text-red-600', border: 'border-red-500' },
};

const PRIORITY_OPTIONS: { value: Priority; label: string; color: string }[] = [
  { value: 'low', label: 'Low', color: 'bg-gray-400' },
  { value: 'medium', label: 'Medium', color: 'bg-blue-400' },
  { value: 'high', label: 'High', color: 'bg-orange-400' },
  { value: 'urgent', label: 'Urgent', color: 'bg-red-500' },
];

const RECURRENCE_OPTIONS: { value: RecurrenceFrequency | ''; label: string }[] = [
  { value: '', label: 'No Recurrence' },
  { value: 'daily', label: 'Daily' },
  { value: 'weekly', label: 'Weekly' },
  { value: 'monthly', label: 'Monthly' },
  { value: 'yearly', label: 'Yearly' },
];

function formatDate(dateString: string | null | undefined): string {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function formatDateForInput(dateString: string | null | undefined): string {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toISOString().slice(0, 16);
}

function isOverdue(dueDate: string | null | undefined): boolean {
  if (!dueDate) return false;
  return new Date(dueDate) < new Date();
}

function parseRecurrenceRule(rule: string | null | undefined): { frequency: RecurrenceFrequency | ''; interval: number } {
  if (!rule) return { frequency: '', interval: 1 };
  try {
    const parsed = JSON.parse(rule);
    return {
      frequency: parsed.frequency || '',
      interval: parsed.interval || 1,
    };
  } catch {
    return { frequency: '', interval: 1 };
  }
}

export default function TaskItem({ task, onTaskUpdate, onTaskDelete }: TaskItemProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [title, setTitle] = useState(task.title);
  const [description, setDescription] = useState(task.description || '');
  const [completed, setCompleted] = useState(task.completed);
  const [priority, setPriority] = useState<Priority>((task.priority as Priority) || 'medium');
  const [dueDate, setDueDate] = useState(formatDateForInput(task.due_date));
  const [reminderTime, setReminderTime] = useState(formatDateForInput(task.reminder_time));
  const [recurrenceFrequency, setRecurrenceFrequency] = useState<RecurrenceFrequency | ''>(
    parseRecurrenceRule(task.recurrence_rule).frequency
  );
  const [recurrenceInterval, setRecurrenceInterval] = useState(
    parseRecurrenceRule(task.recurrence_rule).interval
  );
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const priorityStyle = PRIORITY_COLORS[priority] || PRIORITY_COLORS.medium;

  const handleToggleCompletion = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const updatedTask = await apiClient.toggleTaskCompletion(task.id);
      setCompleted(updatedTask.completed);
      onTaskUpdate(updatedTask);
      toast.success(updatedTask.completed ? 'Task completed! 🎉' : 'Task marked as active');
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
      console.error('Error toggling task completion:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      let recurrenceRule: string | null = null;
      if (recurrenceFrequency) {
        recurrenceRule = JSON.stringify({
          frequency: recurrenceFrequency,
          interval: recurrenceInterval,
        });
      }

      const updateData = {
        title: title.trim(),
        description: description.trim(),
        completed,
        priority,
        due_date: dueDate ? new Date(dueDate).toISOString().slice(0, 19).replace('T', ' ') : null,
        reminder_time: reminderTime ? new Date(reminderTime).toISOString().slice(0, 19).replace('T', ' ') : null,
        recurrence_rule: recurrenceRule,
      };

      const updatedTask = await apiClient.updateTask(task.id, updateData);
      onTaskUpdate(updatedTask);
      toast.success('Task updated successfully!');
      setIsEditing(false);
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
      console.error('Error updating task:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async () => {
    if (window.confirm(`Are you sure you want to delete "${task.title}"?`)) {
      setIsLoading(true);
      try {
        await apiClient.deleteTask(task.id);
        onTaskDelete(task.id);
        toast.success('Task deleted successfully!');
      } catch (err: any) {
        setError(err.message || 'Failed to delete task');
        console.error('Error deleting task:', err);
      } finally {
        setIsLoading(false);
      }
    }
  };

  if (isEditing) {
    return (
      <form onSubmit={handleUpdate} className="border rounded-xl p-6 space-y-4 bg-white shadow-lg">
        {error && (
          <div className="bg-destructive/15 text-destructive p-2 rounded text-sm">
            {error}
          </div>
        )}

        <div className="space-y-2">
          <Label htmlFor={`edit-title-${task.id}`}>Title</Label>
          <Input
            id={`edit-title-${task.id}`}
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            disabled={isLoading}
            className="text-gray-900"
          />
        </div>

        <div className="space-y-2">
          <Label htmlFor={`edit-description-${task.id}`}>Description</Label>
          <Input
            id={`edit-description-${task.id}`}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            disabled={isLoading}
            className="text-gray-900"
          />
        </div>

        <div className="space-y-2">
          <Label>Priority</Label>
          <div className="flex gap-2 flex-wrap">
            {PRIORITY_OPTIONS.map((option) => (
              <button
                key={option.value}
                type="button"
                onClick={() => setPriority(option.value)}
                disabled={isLoading}
                className={`px-3 py-1 rounded-lg text-sm font-medium transition-all ${
                  priority === option.value
                    ? `${option.color} text-white shadow-md`
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-2">
            <Label htmlFor={`edit-dueDate-${task.id}`}>Due Date</Label>
            <Input
              id={`edit-dueDate-${task.id}`}
              type="datetime-local"
              value={dueDate}
              onChange={(e) => setDueDate(e.target.value)}
              disabled={isLoading}
              className="text-gray-900"
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor={`edit-reminderTime-${task.id}`}>Reminder</Label>
            <Input
              id={`edit-reminderTime-${task.id}`}
              type="datetime-local"
              value={reminderTime}
              onChange={(e) => setReminderTime(e.target.value)}
              disabled={isLoading}
              className="text-gray-900"
            />
          </div>
        </div>

        <div className="space-y-2">
          <Label>Recurrence</Label>
          <div className="flex gap-3 items-center">
            <select
              value={recurrenceFrequency}
              onChange={(e) => setRecurrenceFrequency(e.target.value as RecurrenceFrequency | '')}
              disabled={isLoading}
              className="flex-1 border border-gray-300 rounded-lg py-2 px-3 text-gray-900"
            >
              {RECURRENCE_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
            {recurrenceFrequency && (
              <div className="flex items-center gap-2">
                <span className="text-sm text-gray-600">Every</span>
                <Input
                  type="number"
                  min={1}
                  max={365}
                  value={recurrenceInterval}
                  onChange={(e) => setRecurrenceInterval(parseInt(e.target.value) || 1)}
                  disabled={isLoading}
                  className="w-20 text-gray-900"
                />
              </div>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2 pt-4">
          <button
            type="submit"
            disabled={isLoading}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:opacity-50"
          >
            {isLoading ? 'Saving...' : 'Save'}
          </button>
          <button
            type="button"
            onClick={() => {
              setIsEditing(false);
              setTitle(task.title);
              setDescription(task.description || '');
              setPriority((task.priority as Priority) || 'medium');
              setDueDate(formatDateForInput(task.due_date));
              setReminderTime(formatDateForInput(task.reminder_time));
              const recurrence = parseRecurrenceRule(task.recurrence_rule);
              setRecurrenceFrequency(recurrence.frequency);
              setRecurrenceInterval(recurrence.interval);
              setError(null);
            }}
            disabled={isLoading}
            className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-100 disabled:opacity-50"
          >
            Cancel
          </button>
        </div>
      </form>
    );
  }

  return (
    <div
      className={`bg-white rounded-xl p-5 shadow-md border-l-4 ${
        completed
          ? 'border-green-500 bg-green-50/30'
          : priorityStyle.border
      } transition-all duration-300 hover:shadow-lg animate-fade-in`}
      style={{ animationDelay: Math.random() * 0.3 + 's' }}
    >
      {error && (
        <div className="bg-destructive/15 text-destructive p-3 rounded-md mb-3 text-sm">
          {error}
        </div>
      )}

      <div className="flex items-start gap-4">
        <button
          onClick={handleToggleCompletion}
          disabled={isLoading}
          className={`flex-shrink-0 w-6 h-6 rounded-full border-2 flex items-center justify-center mt-1 transition-colors ${
            completed
              ? 'bg-green-500 border-green-500 text-white'
              : 'border-gray-300 hover:border-blue-500'
          }`}
        >
          {completed && (
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
            </svg>
          )}
        </button>

        <div className="flex-grow min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <h3
              className={`font-semibold text-lg ${
                completed ? 'line-through text-gray-500' : 'text-gray-900'
              }`}
            >
              {task.title}
            </h3>
            {/* Priority Badge */}
            <span
              className={`px-2 py-0.5 rounded-full text-xs font-medium ${priorityStyle.bg} ${priorityStyle.text}`}
            >
              {priority.charAt(0).toUpperCase() + priority.slice(1)}
            </span>
            {/* Recurring Badge */}
            {task.recurrence_rule && (
              <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-600 flex items-center gap-1">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                Recurring
              </span>
            )}
          </div>

          {task.description && (
            <p
              className={`mt-2 ${
                completed ? 'line-through text-gray-400' : 'text-gray-600'
              }`}
            >
              {task.description}
            </p>
          )}

          {/* Task metadata */}
          <div className="mt-3 flex flex-wrap gap-3 text-xs text-gray-500">
            {/* Due Date */}
            {task.due_date && (
              <span
                className={`flex items-center gap-1 ${
                  isOverdue(task.due_date) && !completed ? 'text-red-500 font-medium' : ''
                }`}
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                Due: {formatDate(task.due_date)}
                {isOverdue(task.due_date) && !completed && ' (Overdue)'}
              </span>
            )}

            {/* Reminder */}
            {task.reminder_time && (
              <span className="flex items-center gap-1 text-yellow-600">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
                </svg>
                Reminder: {formatDate(task.reminder_time)}
              </span>
            )}

            {/* Created date */}
            {task.created_at && (
              <span className="flex items-center gap-1">
                Created: {new Date(task.created_at).toLocaleDateString()}
              </span>
            )}

            {completed && (
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full bg-green-100 text-green-800">
                <svg className="-ml-0.5 mr-1.5 h-2 w-2 text-green-500" fill="currentColor" viewBox="0 0 8 8">
                  <circle cx="4" cy="4" r="3" />
                </svg>
                Completed
              </span>
            )}
          </div>

          {/* Tags */}
          {task.tags && task.tags.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1">
              {task.tags.map((tag: any, index: number) => (
                <span
                  key={tag.id || index}
                  className="px-2 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-600"
                  style={tag.color ? { backgroundColor: `${tag.color}20`, color: tag.color } : {}}
                >
                  #{tag.name || tag}
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="flex flex-col sm:flex-row gap-2 ml-2">
          <button
            onClick={() => setIsEditing(true)}
            disabled={isLoading}
            className="px-3 py-1 text-sm border border-gray-300 text-gray-700 rounded hover:bg-gray-100 hover:text-gray-900 disabled:opacity-50 flex items-center"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
            Edit
          </button>
          <button
            onClick={handleDelete}
            disabled={isLoading}
            className="px-3 py-1 text-sm text-white bg-red-500 rounded hover:bg-red-600 disabled:opacity-50 flex items-center"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
            Delete
          </button>
        </div>
      </div>
    </div>
  );
}
