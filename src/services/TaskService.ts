import {
  Task,
  TaskInput,
  TaskUpdate,
  TaskStatus,
  ValidationError,
  validateTaskStatus,
  generateNextId,
  sortTasksByCreated,
} from '../models/Task';
import { validateDescription, validateId } from '../lib/validators';
import { StorageService } from './StorageService';

/**
 * TaskService handles all CRUD operations for tasks
 * Provides business logic layer between CLI and storage
 */
export class TaskService {
  private storage: StorageService;

  constructor(storage: StorageService) {
    this.storage = storage;
  }

  /**
   * Add a new task
   * - Validates input
   * - Generates unique ID
   * - Sets default status to 'pending'
   * - Auto-generates timestamps
   */
  async addTask(input: TaskInput): Promise<Task> {
    // Validate description
    validateDescription(input.description);

    // Load existing tasks
    const taskList = await this.storage.load();

    // Generate unique ID
    const newId = generateNextId(taskList.tasks);

    // Create new task
    const now = new Date().toISOString();
    const newTask: Task = {
      id: newId,
      description: input.description.trim(),
      status: 'pending', // Default status
      created_at: now,
      updated_at: null, // Never updated
    };

    // Add to task list
    taskList.tasks.push(newTask);

    // Save to storage
    await this.storage.save(taskList);

    return newTask;
  }

  /**
   * List all tasks with optional status filter
   * - Returns tasks sorted by creation date (newest first)
   * - Can filter by status: 'pending', 'done', or 'all' (default)
   */
  async listTasks(filter?: TaskStatus | 'all'): Promise<Task[]> {
    const taskList = await this.storage.load();
    let tasks = taskList.tasks;

    // Apply status filter if provided (and not 'all')
    if (filter && filter !== 'all') {
      tasks = tasks.filter(t => t.status === filter);
    }

    // Sort by creation date (newest first)
    return sortTasksByCreated(tasks);
  }

  /**
   * Get a single task by ID
   * Throws error if task not found
   */
  async getTaskById(id: number): Promise<Task> {
    const taskList = await this.storage.load();
    const task = taskList.tasks.find(t => t.id === id);

    if (!task) {
      throw new ValidationError('id', `Task with ID ${id} not found`);
    }

    return task;
  }

  /**
   * Update an existing task
   * - Can update description, status, or both
   * - Supports status toggle: pending ↔ done
   * - Updates updated_at timestamp on any change
   * Validates that at least one field is being updated
   */
  async updateTask(id: number, update: TaskUpdate): Promise<Task> {
    // Validate ID
    const validId = validateId(id);

    // Load existing tasks
    const taskList = await this.storage.load();
    const taskIndex = taskList.tasks.findIndex(t => t.id === validId);

    if (taskIndex === -1) {
      throw new ValidationError('id', `Task with ID ${validId} not found`);
    }

    const task = taskList.tasks[taskIndex];

    // Validate that at least one field is being updated
    if (!update.description && !update.status) {
      throw new ValidationError('update', 'No changes specified. Use --description or --status');
    }

    // Update description if provided
    if (update.description !== undefined) {
      validateDescription(update.description);
      task.description = update.description.trim();
    }

    // Update status if provided
    if (update.status !== undefined) {
      validateTaskStatus(update.status);
      task.status = update.status;
    }

    // Set updated_at timestamp
    task.updated_at = new Date().toISOString();

    // Save to storage
    await this.storage.save(taskList);

    return task;
  }

  /**
   * Delete a task by ID
   * - Removes task from array
   * - Does NOT renumber remaining tasks (IDs are never reused)
   */
  async deleteTask(id: number): Promise<void> {
    // Validate ID
    const validId = validateId(id);

    // Load existing tasks
    const taskList = await this.storage.load();
    const taskIndex = taskList.tasks.findIndex(t => t.id === validId);

    if (taskIndex === -1) {
      throw new ValidationError('id', `Task with ID ${validId} not found`);
    }

    // Remove task from array (filter out the task with matching ID)
    taskList.tasks = taskList.tasks.filter(t => t.id !== validId);

    // Save to storage
    await this.storage.save(taskList);
  }

  /**
   * Toggle task status between 'pending' and 'done'
   * Convenience method for quick status toggle
   */
  async toggleTaskStatus(id: number): Promise<Task> {
    const task = await this.getTaskById(id);
    const newStatus: TaskStatus = task.status === 'pending' ? 'done' : 'pending';
    return this.updateTask(id, { status: newStatus });
  }
}
