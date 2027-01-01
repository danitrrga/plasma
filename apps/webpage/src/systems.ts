// The systems a command is shown for, in the order of their tabs.
export const systems = { linux: 'Linux', macos: 'macOS', windows: 'Windows 11' } as const;
export type System = keyof typeof systems;
export const ids = Object.keys(systems) as System[];

/** The system of the browser; Linux when it names neither of the others. */
export const visitorSystem = (): System =>
  navigator.userAgent.includes('Windows') ? 'windows' : navigator.userAgent.includes('Macintosh') ? 'macos' : 'linux';
