'use strict';
const $ = id => document.getElementById(id);
const key = 'forgemind-session-v1';
let state;
try { state = JSON.parse(sessionStorage.getItem(key)); } catch (_) {}
if (!state || !Array.isArray(state.chats) || !state.chats.length || !state.chats.some(c => c.id === state.active)) state = {chats: [], active: null};
let busy = false;
const current = () => state.chats.find(c => c.id === state.active);
function save() { try { sessionStorage.setItem(key, JSON.stringify(state)); } catch (_) {} }
function closeMenu() { document.body.classList.remove('menu-open'); $('menu').setAttribute('aria-expanded', 'false'); }
function newChat() {
  if (busy) return;
  const chat = {id: crypto.randomUUID(), title: 'Nueva conversación', messages: []};
  state.chats.unshift(chat); state.active = chat.id; save(); render(); closeMenu();
}
function bubble(role, text) {
  const article = document.createElement('article'); article.className = `message ${role}`;
  const avatar = document.createElement('div'); avatar.className = 'avatar'; avatar.textContent = role === 'user' ? 'Tú' : '⚙';
  const content = document.createElement('div'); content.className = 'content';
  if (role === 'assistant' && window.marked && window.DOMPurify) content.innerHTML = DOMPurify.sanitize(marked.parse(text), {FORBID_TAGS: ['img','style','iframe','form']});
  else { content.textContent = text; content.style.whiteSpace = 'pre-wrap'; }
  article.append(avatar, content); $('messages').append(article);
}
function render() {
  const chat = current(); $('history').replaceChildren();
  for (const item of state.chats) {
    const button = document.createElement('button'); button.textContent = '◻  ' + item.title;
    button.className = item.id === state.active ? 'active' : ''; button.disabled = busy;
    button.onclick = () => { if (busy) return; state.active = item.id; save(); render(); closeMenu(); };
    $('history').append(button);
  }
  $('welcome').hidden = !!chat.messages.length; $('messages').replaceChildren();
  for (const m of chat.messages) bubble(m.role, m.content);
  $('error-box').hidden = !chat.error; $('error').textContent = chat.error || '';
  const pending = chat.messages.at(-1)?.role === 'user';
  $('prompt').disabled = busy || pending; $('send').disabled = busy || pending;
  $('new-chat').disabled = busy; $('retry').disabled = busy; $('loading').hidden = !busy;
  document.querySelectorAll('[data-prompt]').forEach(b => b.disabled = busy);
}
function scrollDown() { window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'}); }
async function send(text, retry = false) {
  if (busy || (!retry && !text.trim())) return;
  const chat = current();
  if (!retry) {
    if (chat.messages.at(-1)?.role === 'user') return;
    chat.messages.push({role: 'user', content: text.trim()});
    if (chat.messages.length === 1) chat.title = text.trim().slice(0, 45);
  }
  delete chat.error; busy = true; $('prompt').value = ''; save(); render(); scrollDown();
  const controller = new AbortController(); const timeout = setTimeout(() => controller.abort(), 60000);
  try {
    const response = await fetch('/api/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({messages:chat.messages.slice(-19)}), signal:controller.signal});
    let data;
    try { data = await response.json(); } catch (_) { throw new Error('El servidor no pudo completar la respuesta. Vuelve a intentarlo.'); }
    if (!response.ok) throw new Error(data.error || 'No se pudo completar la consulta.');
    if (typeof data.answer !== 'string' || !data.answer.trim()) throw new Error('La respuesta llegó vacía. Vuelve a intentarlo.');
    chat.messages.push({role:'assistant', content:data.answer});
  } catch (error) { chat.error = error.name === 'AbortError' ? 'La consulta tardó demasiado. Vuelve a intentarlo.' : error.message; }
  finally { clearTimeout(timeout); busy = false; save(); render(); scrollDown(); if (!chat.error) $('prompt').focus(); }
}
$('new-chat').onclick = newChat;
$('composer').onsubmit = e => { e.preventDefault(); send($('prompt').value); };
$('retry').onclick = () => send('', true);
$('prompt').onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send($('prompt').value); } };
$('prompt').oninput = () => { $('prompt').style.height = 'auto'; $('prompt').style.height = Math.min($('prompt').scrollHeight,180) + 'px'; };
document.querySelectorAll('[data-prompt]').forEach(b => b.onclick = () => send(b.dataset.prompt));
$('menu').onclick = () => { const open = document.body.classList.toggle('menu-open'); $('menu').setAttribute('aria-expanded', String(open)); };
$('shade').onclick = closeMenu;
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
if (!state.chats.length) newChat(); else { if (current().messages.at(-1)?.role === 'user' && !current().error) current().error = 'La consulta anterior se interrumpió. Puedes reintentar.'; render(); }
