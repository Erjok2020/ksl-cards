/**
 * Free-space check before a module download. The browser reports how much it
 * lets this site store (quota) and how much it already uses (usage). A module
 * is only downloaded when what is left covers its size plus a 20% margin, so
 * a download doesn't stop half way or push the browser into clearing lessons
 * that are already saved.
 */
export type StorageEstimateKb = { usedKb: number; quotaKb: number };

export const SPACE_MARGIN = 1.2;
export const NOT_ENOUGH_SPACE = "Not enough space – remove a module first";

export function freeKb(storage: StorageEstimateKb): number {
  return Math.max(0, storage.quotaKb - storage.usedKb);
}

/** True when a download of `sizeKb` fits. A browser that can't report its
 * storage gets the download rather than a block. */
export function hasRoomFor(sizeKb: number, storage: StorageEstimateKb | null): boolean {
  if (!storage?.quotaKb) return true;
  return freeKb(storage) >= sizeKb * SPACE_MARGIN;
}
