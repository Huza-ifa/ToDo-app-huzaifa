import { StorageService } from '../../services/StorageService';
import { TaskService } from '../../services/TaskService';
import { TaskStatus } from '../../models/Task';
import { info, warning } from '../../lib/logger';
import { formatRelative } from '../../lib/time';
import { resolveDataPath } from '../../lib/validators';

/**
 * Handle the 'list' command
 * Usage: todo list [--status <pending|done|all>]
 */
export async function handleList(options: { status?: 'pending' | 'done' | 'all' } = {}): Promise<number> {
  try {
    // Initialize services
    const dataPath = resolveDataPath();
    const storage = new StorageService(dataPath);
    const taskService = new TaskService(storage);

    // Get tasks with optional filter
    const filter = options.status === 'all' ? undefined : options.status as TaskStatus | undefined;
    const tasks = await taskService.listTasks(filter);

    // Handle empty state
    if (tasks.length === 0) {
      info('No tasks found. Add a task to get started!');
      return 0;
    }

    // Display header
    console.log(`\nTask List (${tasks.length} task${tasks.length > 1 ? 's' : ''})`);
    console.log('');
    console.log('ID  Status  Description              Created');
    console.log('─────────────────────────────────────────────');

    // Display each task
    tasks.forEach(task => {
      const icon = task.status === 'done' ? '✓' : '◐';
      console.log(`${task.id}   ${icon}     ${task.description}  ${formatRelative(task.created_at)}`);
    });

    console.log('');
    return 0;

  } catch (err: any) {
    warning(`Error: ${err.message}`);
    return 2;
  }
}
