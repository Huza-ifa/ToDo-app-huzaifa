/**
 * Example: How to use the TaskService and StorageService
 *
 * This demonstrates the modular architecture - the CLI layer can easily
 * plug into these services without modifying the core logic.
 */

import { StorageService } from './services/StorageService';
import { TaskService } from './services/TaskService';
import { resolveDataPath } from './lib/validators';

async function main() {
  // Initialize services with data file path
  const dataPath = resolveDataPath();
  const storage = new StorageService(dataPath);
  const taskService = new TaskService(storage);

  console.log('=== Terminal To-Do App Demo ===\n');

  // Example 1: Add tasks
  console.log('Adding tasks...');
  const task1 = await taskService.addTask({ description: 'Buy groceries' });
  console.log(`✓ Added: Task ${task1.id} - "${task1.description}"`);

  const task2 = await taskService.addTask({ description: 'Review pull request #123' });
  console.log(`✓ Added: Task ${task2.id} - "${task2.description}"`);

  const task3 = await taskService.addTask({ description: 'Write documentation' });
  console.log(`✓ Added: Task ${task3.id} - "${task3.description}"`);

  // Example 2: List all tasks
  console.log('\nListing all tasks...');
  const allTasks = await taskService.listTasks();
  console.log(`Total: ${allTasks.length} tasks`);
  allTasks.forEach(task => {
    const icon = task.status === 'pending' ? '◐' : '✓';
    console.log(`  ${icon} [${task.id}] ${task.description}`);
  });

  // Example 3: Update task status (toggle pending → done)
  console.log('\nMarking task 1 as done...');
  const updated = await taskService.updateTask(1, { status: 'done' });
  console.log(`✓ Updated: Task ${updated.id} status is now "${updated.status}"`);

  // Example 4: Update task description
  console.log('\nUpdating task 2 description...');
  const updated2 = await taskService.updateTask(2, {
    description: 'Review and merge pull request #123'
  });
  console.log(`✓ Updated: Task ${updated2.id} - "${updated2.description}"`);

  // Example 5: List pending tasks only
  console.log('\nListing pending tasks...');
  const pendingTasks = await taskService.listTasks('pending');
  console.log(`Pending: ${pendingTasks.length} tasks`);
  pendingTasks.forEach(task => {
    console.log(`  ◐ [${task.id}] ${task.description}`);
  });

  // Example 6: Delete task
  console.log('\nDeleting task 3...');
  await taskService.deleteTask(3);
  console.log('✓ Deleted: Task 3');

  // Example 7: Final task list
  console.log('\nFinal task list...');
  const finalTasks = await taskService.listTasks();
  finalTasks.forEach(task => {
    const icon = task.status === 'pending' ? '◐' : '✓';
    console.log(`  ${icon} [${task.id}] ${task.description}`);
  });
}

// Run the demo
main().catch(console.error);
