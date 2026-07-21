chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({
    webmemoryInstalledAt: new Date().toISOString()
  });
});
