// Author: Vu Le Minh
// A busy web server sometimes refuses one of a hundred files. Ask again before giving up.
const WAITS = [400, 1000, 2200]; // ms before each new try

export async function patiently<T>(get: () => Promise<T>): Promise<T> {
  for (const wait of WAITS) {
    try {
      return await get();
    } catch (e) {
      if ((e as { response?: Response }).response?.status === 404) throw e; // it is not there, and never will be
      await new Promise((go) => setTimeout(go, wait * (0.7 + 0.6 * Math.random()))); // not all at the same moment
    }
  }
  return get();
}
