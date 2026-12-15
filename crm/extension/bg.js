// Abre el chat en la pestaña de WhatsApp Web que ya está abierta (y la trae al frente). Si no hay ninguna, abre una.
chrome.runtime.onMessage.addListener(m => {
  if (!m || typeof m.url !== 'string' || !m.url.startsWith('https://web.whatsapp.com/send?')) return;
  chrome.tabs.query({ url: 'https://web.whatsapp.com/*' }, tabs => {
    const t = tabs[0];
    if (!t) return chrome.tabs.create({ url: m.url });
    chrome.tabs.update(t.id, { url: m.url, active: true });
    chrome.windows.update(t.windowId, { focused: true });
  });
});
