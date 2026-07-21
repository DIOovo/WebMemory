import { SavePageError, savePage } from "./services/apiClient";
import { capturePage } from "./services/pageCapture";
import { FloatingSaveButton } from "./ui/floatingButton";
import { ToastManager } from "./ui/toast";

const HOST_ID = "webmemory-shadow-host";

function createHost(): ShadowRoot | null {
  if (document.getElementById(HOST_ID)) {
    return null;
  }

  const host = document.createElement("div");
  host.id = HOST_ID;
  const shadow = host.attachShadow({ mode: "open" });
  document.documentElement.appendChild(host);
  return shadow;
}

function normalizeError(error: unknown): string {
  if (error instanceof SavePageError) {
    return error.message;
  }
  if (error instanceof TypeError) {
    return "Backend unavailable. Please start WebMemory backend.";
  }
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return "Connection failed.";
}

function mount(): void {
  const root = createHost();
  if (!root) {
    return;
  }

  const toast = new ToastManager();
  const button = new FloatingSaveButton({
    onSave: async () => {
      button.setState("saving");

      try {
        const payload = capturePage();
        const result = await savePage(payload);
        button.setState("saved");
        toast.show({
          variant: "success",
          title: "Saved to WebMemory",
          message: payload.title,
          markdownPath: result.markdown_path,
          jsonPath: result.json_path
        });
      } catch (error) {
        button.setState("failed");
        toast.show({
          variant: "error",
          title: "Save failed",
          message: normalizeError(error)
        });
      } finally {
        button.restoreSoon();
      }
    }
  });

  toast.mount(root);
  button.mount(root);
}

mount();
