import pc from 'picocolors';

/**
 * Display success message in green
 */
export function success(message: string): void {
  console.log(`${pc.green('✓')} ${message}`);
}

/**
 * Display error message in red
 */
export function error(message: string): void {
  console.error(`${pc.red('✗')} Error: ${message}`);
}

/**
 * Display warning message in yellow
 */
export function warning(message: string): void {
  console.log(`${pc.yellow('⚠')} ${message}`);
}

/**
 * Display info message in blue
 */
export function info(message: string): void {
  console.log(`${pc.blue('ℹ')} ${message}`);
}

/**
 * Display dimmed/gray message
 */
export function dim(message: string): void {
  console.log(pc.dim(message));
}
