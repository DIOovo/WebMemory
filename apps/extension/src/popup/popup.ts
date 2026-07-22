import { checkBackend } from "../services/apiClient";
import { FloatingPositionManager } from "../ui/positionManager";

const statusEl = document.getElementById("status");
const testButton = document.getElementById("testConnection");
const showButton = document.getElementById("showButton");
const positionManager = new FloatingPositionManager();

async function updateStatus(): Promise<void> {
  if (!statusEl) {
    return;
  }

  statusEl.textContent = "Checking...";
  statusEl.className = "";

  const connected = await checkBackend();
  statusEl.textContent = connected ? "Connected" : "Disconnected";
  statusEl.className = connected ? "connected" : "disconnected";
}

testButton?.addEventListener("click", () => void updateStatus());

showButton?.addEventListener("click", async () => {
  await positionManager.setDisabled(false);
  const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (activeTab?.id) {
    try {
      await chrome.tabs.sendMessage(activeTab.id, { type: "WEBMEMORY_SHOW_BUTTON" });
    } catch {
      // Some Chrome internal pages do not allow content scripts.
    }
  }
  window.close();
});

void updateStatus();
