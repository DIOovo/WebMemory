export type FloatingButtonState = "idle" | "saving" | "saved" | "failed";

type FloatingButtonOptions = {
  onSave: () => void;
};

const LABELS: Record<FloatingButtonState, string> = {
  idle: "🧠",
  saving: "⏳ Saving...",
  saved: "✅ Saved",
  failed: "❌ Failed"
};

export class FloatingSaveButton {
  private readonly button: HTMLButtonElement;
  private resetTimer: number | undefined;

  constructor(private readonly options: FloatingButtonOptions) {
    this.button = document.createElement("button");
    this.button.type = "button";
    this.button.className = "webmemory-save-button";
    this.button.setAttribute("aria-label", "Save page to WebMemory");
    this.button.title = "Save Memory";
    this.button.dataset.state = "idle";
    this.button.textContent = LABELS.idle;
    this.button.addEventListener("click", () => this.options.onSave());
  }

  mount(root: ShadowRoot): void {
    root.append(this.createStyles(), this.button);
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

  private createStyles(): HTMLStyleElement {
    const style = document.createElement("style");
    style.textContent = `
      .webmemory-save-button {
        all: unset;
        box-sizing: border-box;
        position: fixed;
        right: 30px;
        bottom: 30px;
        z-index: 2147483647;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 54px;
        height: 54px;
        padding: 0 18px;
        border-radius: 999px;
        cursor: pointer;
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
    `;
    return style;
  }
}
