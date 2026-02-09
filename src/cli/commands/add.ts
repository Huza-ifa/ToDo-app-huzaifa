import { StorageService } from '../../services/StorageService';
import { TaskService } from '../../services/TaskService';
import { ValidationError } from '../../models/Task';
import { success, error } from '../../lib/logger';
import { resolveDataPath } from '../../lib/validators';

/**
 * Handle the 'add' command
 * Usage: todo add <description>
 */
export async function handleAdd(description: string): Promise<number> {
  try {
    // Validate input
    if (!description || description.trim().length === 0) {
      error('Description cannot be empty');
      return 1;
    }

    // Initialize services
    const dataPath = resolveDataPath();
    const storage = new StorageService(dataPath);
    const taskService = new TaskService(storage);

    // Create task
    const task = await taskService.addTask({ description });

    // Display success
    success(`Task added successfully (ID: ${task.id})`);
    return 0;

  } catch (err: any) {
    if (err instanceof ValidationError) {
      error(err.message);
      return 1;
    }
    error(`Cannot write to file: ${err.message}`);
    return 2;
  }
}
