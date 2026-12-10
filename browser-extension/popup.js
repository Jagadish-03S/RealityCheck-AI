document.getElementById("check-url").addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab && tab.url) {
    const target = `http://localhost:5173/url-scanner?url=${encodeURIComponent(tab.url)}`;
    chrome.tabs.create({ url: target });
  }
});
