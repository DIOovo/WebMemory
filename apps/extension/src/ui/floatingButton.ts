import { FloatingPositionManager, type FloatingButtonPosition } from "./positionManager";

export type FloatingButtonState = "idle" | "saving" | "saved" | "failed";

type FloatingButtonOptions = {
  onSave: () => void;
  onClose?: () => void;
  positionManager?: FloatingPositionManager;
};

const LABELS: Record<FloatingButtonState, string> = {
  idle: "🧠",
  saving: "⏳ Saving...",
  saved: "✅ Saved",
  failed: "❌ Failed"
};

export class FloatingSaveButton {
  private readonly container: HTMLDivElement;
  private readonly button: HTMLButtonElement;
  private readonly closeButton: HTMLButtonElement;
  private readonly positionManager: FloatingPositionManager;
  private resetTimer: number | undefined;
  private drag:
    | {
        startX: number;
        startY: number;
        initialX: number;
        initialY: number;
        moved: boolean;
      }
    | undefined;

  constructor(private readonly options: FloatingButtonOptions) {
    this.positionManager = options.positionManager ?? new FloatingPositionManager();
    this.container = document.createElement("div");
    this.container.className = "webmemory-floating";

    this.button = document.createElement("button");
    this.button.type = "button";
    this.button.className = "webmemory-save-button";
    this.button.setAttribute("aria-label", "Save page to WebMemory");
    this.button.title = "Save Memory";
    this.button.dataset.state = "idle";
    this.button.textContent = LABELS.idle;
    this.button.addEventListener("mousedown", (event) => this.handleMouseDown(event));

    this.closeButton = document.createElement("button");
    this.closeButton.type = "button";
    this.closeButton.className = "webmemory-close-button";
    this.closeButton.setAttribute("aria-label", "Hide WebMemory button");
    this.closeButton.title = "Hide WebMemory button";
    this.closeButton.textContent = "×";
    this.closeButton.addEventListener("click", (event) => {
      event.stopPropagation();
      void this.close();
    });
  }

  async mount(root: ShadowRoot): Promise<void> {
    this.container.append(this.closeButton, this.button);
    root.append(this.createStyles(), this.container);
    await this.applyInitialPosition();
  }

  setState(state: FloatingButtonState): void {
    window.clearTimeout(this.resetTimer);
    this.button.dataset.state = state;
    this.button.textContent = LABELS[state];
    this.button.disabled = state === "saving";
  }

  restoreSoon(delay = 2600): void {
    window.clearTimeout(this.resetTimer);
    this.resetTimer = window.setTimeout(() => {
      this.setState("idle");
    }, delay);
  }

  async close(): Promise<void> {
    await this.positionManager.setDisabled(true);
    this.container.remove();
    this.options.onClose?.();
  }

  private async applyInitialPosition(): Promise<void> {
    const saved = await this.positionManager.getPosition();
    const position = saved ?? this.defaultPosition();
    this.applyPosition(this.clampPosition(position));
  }

  private defaultPosition(): FloatingButtonPosition {
    return {
      x: Math.max(20, window.innerWidth - 74),
      y: Math.max(20, window.innerHeight - 74)
    };
  }

  private handleMouseDown(event: MouseEvent): void {
    if (event.button !== 0 || this.button.disabled) {
      return;
    }

    event.preventDefault();
    const rect = this.container.getBoundingClientRect();
    this.drag = {
      startX: event.clientX,
      startY: event.clientY,
      initialX: rect.left,
      initialY: rect.top,
      moved: false
    };
    this.container.dataset.dragging = "true";

    window.addEventListener("mousemove", this.handleMouseMove, true);
    window.addEventListener("mouseup", this.handleMouseUp, true);
  }

  private readonly handleMouseMove = (event: MouseEvent): void => {
    if (!this.drag) {
      return;
    }

    const dx = event.clientX - this.drag.startX;
    const dy = event.clientY - this.drag.startY;
    if (Math.hypot(dx, dy) > 5) {
      this.drag.moved = true;
    }

    this.applyPosition(
      this.clampPosition({
        x: this.drag.initialX + dx,
        y: this.drag.initialY + dy
      })
    );
  };

  private readonly handleMouseUp = (event: MouseEvent): void => {
    if (!this.drag) {
      return;
    }

    const dx = event.clientX - this.drag.startX;
    const dy = event.clientY - this.drag.startY;
    const distance = Math.hypot(dx, dy);
    const finalPosition = this.clampPosition({
      x: this.drag.initialX + dx,
      y: this.drag.initialY + dy
    });
    const wasDrag = this.drag.moved || distance >= 5;

    this.applyPosition(finalPosition);
    void this.positionManager.savePosition(finalPosition);
    this.drag = undefined;
    delete this.container.dataset.dragging;

    window.removeEventListener("mousemove", this.handleMouseMove, true);
    window.removeEventListener("mouseup", this.handleMouseUp, true);

    if (!wasDrag) {
      this.options.onSave();
    }
  };

  private applyPosition(position: FloatingButtonPosition): void {
    this.container.style.left = `${position.x}px`;
    this.container.style.top = `${position.y}px`;
  }

  private clampPosition(position: FloatingButtonPosition): FloatingButtonPosition {
    const rect = this.container.getBoundingClientRect();
    const width = rect.width || 54;
    const height = rect.height || 54;
    return {
      x: Math.min(Math.max(8, position.x), Math.max(8, window.innerWidth - width - 8)),
      y: Math.min(Math.max(8, position.y), Math.max(8, window.innerHeight - height - 8))
    };
  }

  private createStyles(): HTMLStyleElement {
    const style = document.createElement("style");
    style.textContent = `
      .webmemory-floating {
        all: initial;
        box-sizing: border-box;
        position: fixed;
        left: 20px;
        top: 20px;
        z-index: 2147483647;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: max-content;
        height: 54px;
        font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        user-select: none;
      }

      .webmemory-floating *,
      .webmemory-floating *::before,
      .webmemory-floating *::after {
        box-sizing: border-box;
      }

      .webmemory-save-button {
        all: unset;
        box-sizing: border-box;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 54px;
        height: 54px;
        padding: 0 18px;
        border-radius: 999px;
        cursor: grab;
        background: #111827;
        color: #ffffff;
        font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 15px;
        font-weight: 700;
        line-height: 1;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.28);
        border: 1px solid rgba(255, 255, 255, 0.16);
        transition: transform 140ms ease, background 140ms ease, box-shadow 140ms ease, min-width 140ms ease;
        user-select: none;
        white-space: nowrap;
      }

      .webmemory-floating[data-dragging="true"] .webmemory-save-button {
        cursor: grabbing;
        transform: translateY(0) scale(1.02);
      }

      .webmemory-save-button[data-state="idle"] {
        width: 54px;
        padding: 0;
        font-size: 25px;
      }

      .webmemory-save-button:hover {
        transform: translateY(-2px);
        background: #0f766e;
        box-shadow: 0 18px 42px rgba(15, 118, 110, 0.32);
      }

      .webmemory-save-button:active {
        transform: translateY(0) scale(0.98);
      }

      .webmemory-save-button:disabled {
        cursor: wait;
      }

      .webmemory-save-button[data-state="saving"] {
        background: #2563eb;
      }

      .webmemory-save-button[data-state="saved"] {
        background: #15803d;
      }

      .webmemory-save-button[data-state="failed"] {
        background: #b91c1c;
      }

      .webmemory-close-button {
        all: unset;
        box-sizing: border-box;
        position: absolute;
        right: -7px;
        top: -9px;
        z-index: 1;
        display: none;
        align-items: center;
        justify-content: center;
        width: 22px;
        height: 22px;
        border-radius: 999px;
        cursor: pointer;
        background: #ffffff;
        color: #111827;
        border: 1px solid rgba(17, 24, 39, 0.12);
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.18);
        font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 16px;
        font-weight: 760;
        line-height: 1;
      }

      .webmemory-floating:hover .webmemory-close-button,
      .webmemory-close-button:hover {
        display: inline-flex;
      }

      .webmemory-close-button:hover {
        background: #fee2e2;
        color: #991b1b;
      }
    `;
    return style;
  }
}
