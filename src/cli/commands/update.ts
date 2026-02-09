import { StorageService } from '../../services/StorageService';
import { TaskService } from '../../services/TaskService';
import { TaskUpdate, ValidationError } from '../../models/Task';
import { success, error, info } from '../../lib/logger';
import { resolveDataPath } from '../../lib/validators';

/**
 * Handle the 'update' command
 * Usage: todo update <id> [--description <text>] [--status <pending|done>]
 */
export async function handleUpdate(
  idStr: string,
  options: { description?: string; status?: 'pending' | 'done' } = {}
): Promise<number> {
  try {
    // Validate ID
    const id = parseInt(idStr, 10);
    if (isNaN(id) || id < 1) {
      error('ID must be a positive integer');
      return 1;
    }

    // Check if any changes specified
    if (!options.description && !options.status) {
      info('No changes specified. Use --description or --status');
      return 2;
    }

    // Initialize services
    const dataPath = resolveDataPath();
    const storage = new StorageService(dataPath);
    const taskService = new TaskService(storage);

    // Build update object
    const update: TaskUpdate = {};
    if (options.description !== undefined) {
      update.description = options.description;
    }
    if (options.status !== undefined) {
      update.status = options.status;
    }

    // Update task
    const task = await taskService.updateTask(id, update);

    // Display success
    success(`Task updated successfully (ID: ${task.id})`);
    return 0;

  } catch (err: any) {
    if (err instanceof ValidationError) {
      error(err.message);
      return 1;
    }
    error(err.message);
    return 3;
  }
}
