type ToastVariant = "success" | "error";

type ToastOptions = {
  variant: ToastVariant;
  title: string;
  message: string;
  markdownPath?: string;
  jsonPath?: string;
};

export class ToastManager {
  private readonly container: HTMLDivElement;
  private hideTimer: number | undefined;

  constructor() {
    this.container = document.createElement("div");
    this.container.className = "webmemory-toast-container";
  }

  mount(root: ShadowRoot): void {
    root.append(this.createStyles(), this.container);
  }

  show(options: ToastOptions): void {
    window.clearTimeout(this.hideTimer);
    this.container.replaceChildren(this.renderToast(options));
    this.container.dataset.visible = "true";
    this.hideTimer = window.setTimeout(() => this.hide(), 5200);
  }

  hide(): void {
    this.container.dataset.visible = "false";
  }

  private renderToast(options: ToastOptions): HTMLElement {
    const toast = document.createElement("section");
    toast.className = "webmemory-toast";
    toast.dataset.variant = options.variant;
    toast.setAttribute("role", options.variant === "error" ? "alert" : "status");

    const icon = document.createElement("div");
    icon.className = "webmemory-toast-icon";
    icon.textContent = options.variant === "success" ? "✅" : "❌";

    const body = document.createElement("div");
    body.className = "webmemory-toast-body";

    const title = document.createElement("strong");
    title.textContent = options.title;

    const message = document.createElement("p");
    message.textContent = options.message;

    body.append(title, message);

    if (options.markdownPath || options.jsonPath) {
      const paths = document.createElement("div");
      paths.className = "webmemory-toast-paths";
      if (options.markdownPath) {
        paths.append(this.pathLine("Markdown", options.markdownPath));
      }
      if (options.jsonPath) {
        paths.append(this.pathLine("JSON", options.jsonPath));
      }
      body.append(paths);
    }

    toast.append(icon, body);
    return toast;
  }

  private pathLine(label: string, value: string): HTMLElement {
    const row = document.createElement("div");
    const name = document.createElement("span");
    const path = document.createElement("code");
    name.textContent = `${label}:`;
    path.textContent = value;
    row.append(name, path);
    return row;
  }

  private createStyles(): HTMLStyleElement {
    const style = document.createElement("style");
    style.textContent = `
      .webmemory-toast-container {
        all: initial;
        position: fixed;
        right: 30px;
        bottom: 90px;
        z-index: 2147483647;
        width: min(390px, calc(100vw - 60px));
        opacity: 0;
        transform: translateY(10px);
        pointer-events: none;
        transition: opacity 160ms ease, transform 160ms ease;
        font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      }

      .webmemory-toast-container[data-visible="true"] {
        opacity: 1;
        transform: translateY(0);
      }

      .webmemory-toast {
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 28px minmax(0, 1fr);
        gap: 10px;
        width: 100%;
        padding: 14px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.96);
        color: #111827;
        border: 1px solid rgba(17, 24, 39, 0.12);
        box-shadow: 0 18px 46px rgba(0, 0, 0, 0.22);
        backdrop-filter: blur(18px);
      }

      .webmemory-toast[data-variant="error"] {
        border-color: rgba(185, 28, 28, 0.22);
      }

      .webmemory-toast-icon {
        display: grid;
        place-items: center;
        width: 28px;
        height: 28px;
        font-size: 17px;
      }

      .webmemory-toast-body {
        min-width: 0;
      }

      .webmemory-toast strong {
        display: block;
        margin: 0 0 4px;
        overflow: hidden;
        color: #111827;
        font-size: 14px;
        line-height: 1.25;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .webmemory-toast p {
        margin: 0;
        color: #4b5563;
        font-size: 12px;
        line-height: 1.45;
      }

      .webmemory-toast-paths {
        display: grid;
        gap: 4px;
        margin-top: 10px;
        padding-top: 10px;
        border-top: 1px solid #e5e7eb;
      }

      .webmemory-toast-paths div {
        display: grid;
        grid-template-columns: 72px minmax(0, 1fr);
        gap: 6px;
        align-items: baseline;
        color: #6b7280;
        font-size: 11px;
        line-height: 1.35;
      }

      .webmemory-toast-paths code {
        overflow: hidden;
        color: #111827;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    `;
    return style;
  }
}
