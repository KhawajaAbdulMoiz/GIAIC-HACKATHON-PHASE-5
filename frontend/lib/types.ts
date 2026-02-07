import { z } from 'zod';

// User-related types
export const UserSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  createdAt: z.string().datetime(),
  updatedAt: z.string().datetime(),
});

export type User = z.infer<typeof UserSchema>;

// Priority levels
export type Priority = 'low' | 'medium' | 'high' | 'urgent';

// Recurrence frequency
export type RecurrenceFrequency = 'daily' | 'weekly' | 'monthly' | 'yearly';

// Tag type
export const TagSchema = z.object({
  id: z.string().uuid(),
  name: z.string().min(1).max(50),
  color: z.string().optional(),
  user_id: z.string().uuid(),
  created_at: z.string().datetime(),
});

export type Tag = z.infer<typeof TagSchema>;

// Recurrence rule type
export interface RecurrenceRule {
  frequency: RecurrenceFrequency;
  interval: number;
  days_of_week?: string[];
  day_of_month?: number;
  end_condition?: {
    type: 'after_occurrences' | 'on_date' | 'never';
    count?: number;
    date?: string;
  };
}

// Task-related types
export const TaskSchema = z.object({
  id: z.string().uuid(),
  title: z.string().min(1, 'Title is required').max(255),
  description: z.string().optional().nullable(),
  completed: z.boolean().default(false),
  user_id: z.string().uuid(),
  priority: z.enum(['low', 'medium', 'high', 'urgent']).default('medium'),
  due_date: z.string().datetime().nullable().optional(),
  reminder_time: z.string().datetime().nullable().optional(),
  recurrence_rule: z.string().nullable().optional(),
  parent_task_id: z.string().uuid().nullable().optional(),
  next_occurrence_id: z.string().uuid().nullable().optional(),
  tags: z.array(z.any()).default([]),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime(),
});

export type Task = z.infer<typeof TaskSchema>;

export const CreateTaskSchema = TaskSchema.omit({
  id: true,
  user_id: true,
  created_at: true,
  updated_at: true,
});

export type CreateTask = z.infer<typeof CreateTaskSchema>;

export const UpdateTaskSchema = TaskSchema.partial().omit({
  id: true,
  user_id: true,
  created_at: true,
  updated_at: true,
});

export type UpdateTask = z.infer<typeof UpdateTaskSchema>;