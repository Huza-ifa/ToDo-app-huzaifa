import { createInterface } from 'readline';
import { StorageService } from '../../services/StorageService';
import { TaskService } from '../../services/TaskService';
import { ValidationError } from '../../models/Task';
import { success, error, info } from '../../lib/logger';
import { resolveDataPath } from '../../lib/validators';

/**
 * Prompt user for y/n confirmation
 */
function confirm(message: string): Promise<boolean> {
  const rl = createInterface({
    input: process.stdin,
    output: process.stdout
  });

  return new Promise(resolve => {
    rl.question(`${message} (y/n): `, (answer) => {
      rl.close();
      resolve(answer.toLowerCase() === 'y');
    });
  });
}

/**
 * Handle the 'delete' command
 * Usage: todo delete <id>
 */
export async function handleDelete(idStr: string): Promise<number> {
  try {
    // Validate ID
    const id = parseInt(idStr, 10);
    if (isNaN(id) || id < 1) {
      error('ID must be a positive integer');
      return 1;
    }

    // Initialize services
    const dataPath = resolveDataPath();
    const storage = new StorageService(dataPath);
    const taskService = new TaskService(storage);

    // Get task details first
    const task = await taskService.getTaskById(id);

    // Display task to delete
    console.log('');
    console.log('Task to delete:');
    console.log(`  ID: ${task.id}`);
    console.log(`  Description: ${task.description}`);
    console.log(`  Status: ${task.status}`);
    console.log('');

    // Prompt for confirmation
    const confirmed = await confirm('Are you sure you want to delete this task?');

    if (!confirmed) {
      info('Task not deleted');
      return 2;
    }

    // Delete the task
    await taskService.deleteTask(id);

    // Display success
    success(`Task deleted successfully (ID: ${id})`);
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
