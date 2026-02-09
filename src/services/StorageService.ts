import { writeFile, rename, readFile, mkdir } from 'fs/promises';
import { dirname } from 'path';
import { TaskList, ValidationError } from '../models/Task';
import { warning } from '../lib/logger';

/**
 * StorageService handles atomic file I/O operations for task data
 * Implements atomic writes (temp + rename) to prevent data corruption
 */
export class StorageService {
  private dataPath: string;

  constructor(dataPath: string) {
    this.dataPath = dataPath;
  }

  /**
   * Load tasks from JSON file
   * - Returns empty TaskList if file doesn't exist (first run)
   * - Attempts backup restore if main file is corrupted
   */
  async load(): Promise<TaskList> {
    try {
      const json = await readFile(this.dataPath, 'utf8');
      const data = JSON.parse(json) as TaskList;

      // Validate unique IDs on load
      if (data.tasks && data.tasks.length > 0) {
        const ids = new Set(data.tasks.map(t => t.id));
        if (ids.size !== data.tasks.length) {
          throw new ValidationError('id', 'Duplicate task IDs detected in data file');
        }
      }

      return data;
    } catch (error: any) {
      if (error.code === 'ENOENT') {
        // File doesn't exist, return empty TaskList
        return { version: '1.0', tasks: [] };
      }

      if (error instanceof SyntaxError || error.name === 'SyntaxError') {
        // Corrupted JSON - try backup
        warning('Corrupted data file, attempting to restore from backup...');
        return await this.loadFromBackup();
      }

      throw error;
    }
  }

  /**
   * Save tasks to JSON file using atomic write pattern
   * Process: write to temp file → atomic rename → cleanup on failure
   */
  async save(data: TaskList): Promise<void> {
    // Ensure directory exists
    await mkdir(dirname(this.dataPath), { recursive: true });

    // Create backup before overwriting
    await this.createBackup();

    // Atomic write: write to temp file first
    const tempPath = `${this.dataPath}.tmp.${process.pid}`;
    const json = JSON.stringify(data, null, 2);

    try {
      await writeFile(tempPath, json, 'utf8');
      // Atomic rename (POSIX: overwrites target, Windows: may fail if target exists)
      await rename(tempPath, this.dataPath);
    } catch (error) {
      // Cleanup temp file if rename fails
      try {
        const fs = await import('fs/promises');
        await fs.unlink(tempPath);
      } catch {
        // Ignore cleanup error
      }
      throw error;
    }
  }

  /**
   * Create backup of existing data file
   */
  private async createBackup(): Promise<void> {
    try {
      const backupPath = `${this.dataPath}.backup`;
      const fs = await import('fs/promises');
      await fs.copyFile(this.dataPath, backupPath);
    } catch {
      // Ignore backup errors (file might not exist yet)
    }
  }

  /**
   * Load from backup file
   */
  private async loadFromBackup(): Promise<TaskList> {
    try {
      const backupPath = `${this.dataPath}.backup`;
      const json = await readFile(backupPath, 'utf8');
      return JSON.parse(json) as TaskList;
    } catch {
      // Backup also failed, return empty TaskList
      warning('Backup unavailable, starting with empty task list');
      return { version: '1.0', tasks: [] };
    }
  }
}
