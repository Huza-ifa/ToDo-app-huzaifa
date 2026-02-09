import { cac } from 'cac';
import { handleAdd } from './commands/add';
import { handleList } from './commands/list';
import { handleUpdate } from './commands/update';
import { handleDelete } from './commands/delete';

/**
 * CLI setup using CAC framework
 */
const cli = cac('todo');

// Add command
cli
  .command('add <description>')
  .alias('a')
  .action(handleAdd);

// List command
cli
  .command('list')
  .alias('ls')
  .option('--status <status>', 'Filter by status (pending|done|all)', { default: 'all' })
  .action(handleList);

// Update command
cli
  .command('update <id>')
  .alias('u')
  .option('--description <text>', 'New task description')
  .option('--status <status>', 'New status (pending|done)')
  .action(handleUpdate);

// Delete command
cli
  .command('delete <id>')
  .alias('rm')
  .action(handleDelete);

// Global help and version
cli.help();
cli.version('1.0.0');

// Parse and execute
cli.parse();
