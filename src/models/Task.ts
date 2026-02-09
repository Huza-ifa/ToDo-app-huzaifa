/**
 * Valid task status values
 */
export type TaskStatus = 'pending' | 'done';

/**
 * Complete task data structure
 */
export interface Task {
  /** Unique numeric identifier (auto-generated, immutable) */
  id: number;
  /** Task description (1-1000 characters, required) */
  description: string;
  /** Current task status */
  status: TaskStatus;
  /** ISO 8601 timestamp of task creation (immutable) */
  created_at: string;
  /** ISO 8601 timestamp of last modification (null if never updated) */
  updated_at: string | null;
}

/**
 * Input for creating a new task
 */
export interface TaskInput {
  description: string;
}

/**
 * Input for updating an existing task
 */
export interface TaskUpdate {
  description?: string;
  status?: TaskStatus;
}

/**
 * Root storage container
 */
export interface TaskList {
  /** Schema version for backward compatibility */
  version: string;
  /** Array of all tasks, sorted by creation date (newest first) */
  tasks: Task[];
}

/**
 * Validation error class
 */
export class ValidationError extends Error {
  constructor(
    public field: string,
    message: string
  ) {
    super(`Validation error for ${field}: ${message}`);
    this.name = 'ValidationError';
  }
}

/**
 * Validate task input
 */
export function validateTaskInput(input: TaskInput): void {
  if (!input.description || input.description.trim().length === 0) {
    throw new ValidationError('description', 'Description is required');
  }

  if (input.description.length > 1000) {
    throw new ValidationError('description', 'Description too long (max 1000 characters)');
  }
}

/**
 * Validate task status
 */
export function validateTaskStatus(status: string): asserts status is TaskStatus {
  if (status !== 'pending' && status !== 'done') {
    throw new ValidationError('status', `Invalid status: ${status}`);
  }
}

/**
 * Generate next unique ID
 */
export function generateNextId(tasks: Task[]): number {
  if (tasks.length === 0) return 1;
  return Math.max(...tasks.map(t => t.id)) + 1;
}

/**
 * Check for duplicate task IDs
 */
export function validateUniqueIds(tasks: Task[]): void {
  const ids = new Set(tasks.map(t => t.id));
  if (ids.size !== tasks.length) {
    throw new ValidationError('id', 'Duplicate task IDs detected');
  }
}

/**
 * Sort tasks by creation date (newest first)
 */
export function sortTasksByCreated(tasks: Task[]): Task[] {
  return [...tasks].sort((a, b) =>
    new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  );
}
