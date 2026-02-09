import { ValidationError } from '../models/Task';

/**
 * Validate description text
 */
export function validateDescription(description: string): void {
  const trimmed = description.trim();

  if (trimmed.length === 0) {
    throw new ValidationError('description', 'Description cannot be empty');
  }

  if (trimmed.length > 1000) {
    throw new ValidationError('description', 'Description too long (max 1000 characters)');
  }
}

/**
 * Validate task ID (positive integer)
 */
export function validateId(id: number | string): number {
  const numId = typeof id === 'string' ? parseInt(id, 10) : id;

  if (isNaN(numId) || numId < 1 || !Number.isInteger(numId)) {
    throw new ValidationError('id', 'ID must be a positive integer');
  }

  return numId;
}

/**
 * Resolve data file path from flag, env var, or default
 */
export function resolveDataPath(flagPath?: string): string {
  if (flagPath) return flagPath;

  const envPath = process.env.TODO_DATA_PATH;
  if (envPath) return envPath;

  // Default: ~/.todo-app/tasks.json
  const homeDir = process.env.HOME || process.env.USERPROFILE || '.';
  return `${homeDir}/.todo-app/tasks.json`;
}
