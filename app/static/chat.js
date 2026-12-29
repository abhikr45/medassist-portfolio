const form = document.querySelector('form');
const promptBox = form.querySelector('textarea');
const thread = document.querySelector('.thread');
const statusLine = document.querySelector('[role=status]');

function resizeInput() {
  promptBox.style.height = 'auto';
  promptBox.style.height = promptBox.scrollHeight + 'px';
}
promptBox.addEventListener('input', resizeInput);
document.fonts.ready.then(() => {
  resizeInput();
  if (thread) thread.scrollTop = thread.scrollHeight;
});
promptBox.addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    form.requestSubmit();
  }
});
document.querySelectorAll('[data-question]').forEach(button => {
  button.onclick = () => {
    promptBox.value = button.dataset.question;
    resizeInput();
    promptBox.focus();
  };
});
document.querySelector('#info').onclick = () => document.querySelector('#about').showModal();
document.querySelector('#new').onclick = () => {
  if (thread || promptBox.value.trim()) document.querySelector('#reset').showModal();
  else promptBox.focus();
};
document.querySelectorAll('[data-close]').forEach(button => {
  button.onclick = () => button.closest('dialog').close();
});
function busy(value) {
  promptBox.readOnly = value;
  statusLine.hidden = !value;
  document.querySelectorAll('form button, #new, [data-question]').forEach(b => b.disabled = value);
}
form.onsubmit = event => {
  if (promptBox.readOnly || !promptBox.value.trim()) {
    event.preventDefault();
    promptBox.focus();
    return;
  }
  busy(true);
};
window.addEventListener('pageshow', () => busy(false));
