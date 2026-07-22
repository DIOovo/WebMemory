export type FloatingButtonPosition = {
  x: number;
  y: number;
};

type WebMemoryStorage = {
  floatingButtonPosition?: FloatingButtonPosition;
  floatingButtonDisabled?: boolean;
};

const POSITION_KEY = "floatingButtonPosition";
const DISABLED_KEY = "floatingButtonDisabled";

export class FloatingPositionManager {
  async getPosition(): Promise<FloatingButtonPosition | null> {
    const data = await this.getStorage([POSITION_KEY]);
    const position = data.floatingButtonPosition;
    if (
      position &&
      Number.isFinite(position.x) &&
      Number.isFinite(position.y)
    ) {
      return position;
    }
    return null;
  }

  async savePosition(position: FloatingButtonPosition): Promise<void> {
    await this.setStorage({
      [POSITION_KEY]: {
        x: Math.round(position.x),
        y: Math.round(position.y)
      }
    });
  }

  async isDisabled(): Promise<boolean> {
    const data = await this.getStorage([DISABLED_KEY]);
    return data.floatingButtonDisabled === true;
  }

  async setDisabled(disabled: boolean): Promise<void> {
    await this.setStorage({ [DISABLED_KEY]: disabled });
  }

  private getStorage(keys: string[]): Promise<WebMemoryStorage> {
    return new Promise((resolve) => {
      chrome.storage.local.get(keys, (items) => {
        resolve(items as WebMemoryStorage);
      });
    });
  }

  private setStorage(values: Record<string, unknown>): Promise<void> {
    return new Promise((resolve) => {
      chrome.storage.local.set(values, () => resolve());
    });
  }
}
