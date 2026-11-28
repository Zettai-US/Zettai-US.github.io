(() => {
  'use strict';
  const language = () => document.documentElement.lang.startsWith('zh') ? 'zh' : 'en';
  function translate() {
    document.querySelectorAll('[data-copy-en]').forEach(element => {
      element.textContent = element.dataset[language() === 'zh' ? 'copyZh' : 'copyEn'];
    });
  }
  translate();
  new MutationObserver(translate).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});

  document.querySelectorAll('.config-selector').forEach((selector, group) => {
    const tabs = [...selector.querySelectorAll('.config-button')];
    const panels = selector.parentElement.querySelectorAll('.config-panel');
    selector.setAttribute('role', 'tablist');
    selector.setAttribute('aria-label', 'Product configuration');
    const sync = () => tabs.forEach((tab, i) => {
      const active = tab.classList.contains('active');
      tab.id = `product-tab-${group}-${i}`;
      tab.setAttribute('role', 'tab');
      tab.setAttribute('aria-selected', String(active));
      tab.setAttribute('aria-controls', `product-panel-${group}-${i}`);
      tab.tabIndex = active ? 0 : -1;
      panels[i].id = `product-panel-${group}-${i}`;
      panels[i].setAttribute('role', 'tabpanel');
      panels[i].setAttribute('aria-labelledby', tab.id);
    });
    sync();
    selector.addEventListener('click', sync);
    selector.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      const current = tabs.indexOf(document.activeElement);
      if (current < 0) return;
      event.preventDefault();
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (current + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
      tabs[next].click();
      tabs[next].focus();
    });
  });

  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const button = document.getElementById('mobile-menu-btn');
    const menu = document.getElementById('mobile-menu');
    if (button && menu && button.getAttribute('aria-expanded') === 'true') {
      menu.classList.add('hidden');
      button.setAttribute('aria-expanded', 'false');
      button.focus();
    }
  });

  const form = document.getElementById('inquiry-form');
  if (form) form.addEventListener('submit', event => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const data = new FormData(form);
    const subject = `Zettai pilot inquiry: ${data.get('workload')}`;
    const body = `Workload: ${data.get('workload')}\nDeployment: ${data.get('deployment')}\n\n${data.get('details')}\n`;
    const link = document.getElementById('inquiry-draft');
    link.href = `mailto:vickie@zettai.us?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    link.hidden = false;
    document.getElementById('inquiry-status').textContent = language() === 'zh' ? '邮件草稿已准备好。点击下方链接，在邮件应用中检查并发送。' : 'Your draft is ready. Open it below to review and send in your email app.';
    link.focus();
  });
})();
