// Le avisa al CRM que la extensión está, y le pasa al fondo los chats que el CRM quiere abrir.
document.documentElement.dataset.crmWa = '1';
window.addEventListener('message', e => {
  if (e.source === window && e.data && e.data.tipo === 'crm-wa') chrome.runtime.sendMessage({ url: e.data.url });
});
