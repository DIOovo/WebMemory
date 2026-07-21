import { checkBackend } from "../services/apiClient";

const statusEl = document.getElementById("status");
const testButton = document.getElementById("testConnection");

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

void updateStatus();
