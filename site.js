(function () {
  const CART_KEY = 'seyid_cart';
  const markets={NG:{symbol:'₦',rate:1,locale:'en-NG'},EU:{symbol:'€',rate:.00055,locale:'en-IE'},UK:{symbol:'£',rate:.00047,locale:'en-GB'}};
  const money = value => { const m=markets[localStorage.getItem('seyid_market')||'NG']; return `${m.symbol}${Math.round(Number(value||0)*m.rate).toLocaleString(m.locale)}`; };
  async function api(path, options = {}) {
    if (location.protocol === 'file:' && (!options.method || options.method === 'GET')) {
      if (path.startsWith('/products/')) return { product: SEYID_CATALOG.find(p => p.id === Number(path.split('/').pop())) };
      if (path.startsWith('/products')) {
        let products=[...SEYID_CATALOG]; const params=new URLSearchParams(path.split('?')[1]||'');
        if(params.get('featured')==='1') products=products.filter(p=>p.featured);
        return {products};
      }
    }
    let session={}; try{session=JSON.parse(localStorage.getItem('seyid_session')||'{}')}catch{}
    const response = await fetch(`/api${path}`, { ...options, headers: { 'Content-Type': 'application/json', ...(session.token?{'Authorization':`Bearer ${session.token}`}:{}) , ...(options.headers || {}) } });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || 'Something went wrong');
    return data;
  }
  function cart() { try { return JSON.parse(localStorage.getItem(CART_KEY)) || []; } catch { return []; } }
  function saveCart(items) { localStorage.setItem(CART_KEY, JSON.stringify(items)); updateBadges(); window.dispatchEvent(new Event('site:cart')); }
  function addToCart(product, quantity = 1) {
    const items = cart(), found = items.find(x => x.product_id === product.id);
    if (found) found.quantity += quantity;
    else items.push({ product_id: product.id, name: product.name, price: product.price, image: product.image, quantity });
    saveCart(items); popCartBadges(); toast(`${product.name} added to your bag`); return items;
  }
  function updateBadges() { const count = cart().reduce((n, x) => n + x.quantity, 0); document.querySelectorAll('[data-cart-count]').forEach(x => x.textContent = count); }
  function popCartBadges() {
    document.querySelectorAll('[data-cart-count]').forEach(x => {
      x.animate([{ transform:'scale(1)' },{ transform:'scale(1.38)' },{ transform:'scale(1)' }], { duration:360, easing:'cubic-bezier(.2,.9,.2,1.12)' });
    });
  }
  function toast(message, type = 'success') {
    let el = document.getElementById('site-toast');
    if (!el) { el = document.createElement('div'); el.id='site-toast'; el.className='fixed bottom-5 left-1/2 z-[100] -translate-x-1/2 rounded-full px-6 py-3 text-sm font-semibold text-white shadow-2xl transition'; document.body.appendChild(el); }
    el.classList.remove('opacity-0','pointer-events-none'); el.classList.toggle('bg-red-600',type==='error'); el.classList.toggle('bg-zinc-900',type!=='error'); el.textContent=message;
    clearTimeout(el._timer); el._timer=setTimeout(()=>el.classList.add('opacity-0','pointer-events-none'),3000);
  }
  function initMotion() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const revealSelector = [
      'main > section',
      'main > div',
      'form',
      '#product-grid > div',
      '#grid > article',
      '.grid > article',
      '.grid > div',
      'section.rounded-3xl',
      'table',
      'tbody > tr'
    ].join(',');
    const seen = new WeakSet();
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('motion-in');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold:.12, rootMargin:'0px 0px -8% 0px' });
    function prime(root = document) {
      const self = root.matches?.(revealSelector) ? [root] : [];
      const nodes = [...self, ...root.querySelectorAll?.(revealSelector) || []].filter(el => !seen.has(el) && !el.closest('nav') && el.offsetParent !== null);
      nodes.forEach((el, i) => {
        seen.add(el);
        el.classList.add('motion-reveal');
        el.style.setProperty('--motion-index', i % 12);
        observer.observe(el);
      });
      document.querySelectorAll('.grid,#product-grid,#grid').forEach(el => el.classList.add('motion-stagger'));
      document.querySelectorAll('a[href*="shop"],button[type="submit"],button:not([disabled])').forEach((el, i) => {
        if (i < 12) el.classList.add(i % 3 === 0 ? 'pulse-soft' : 'shine-sweep');
      });
      document.querySelectorAll('.fixed.bottom-5,.fixed.bottom-8').forEach(el => el.classList.add('float-soft'));
    }
    prime();
    new MutationObserver(mutations => mutations.forEach(m => m.addedNodes.forEach(node => {
      if (node.nodeType === 1) requestAnimationFrame(() => prime(node));
    }))).observe(document.body, { childList:true, subtree:true });
    document.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (!link || link.target || link.href.includes('#') || link.href.startsWith('javascript:')) return;
      const url = new URL(link.href, location.href);
      if (url.origin !== location.origin || !url.pathname.endsWith('.html')) return;
      event.preventDefault();
      document.body.classList.add('page-is-leaving');
      setTimeout(() => { location.href = link.href; }, 140);
    });
  }
  window.Site = { api, cart, saveCart, addToCart, updateBadges, money, toast };
  document.addEventListener('DOMContentLoaded', () => { updateBadges(); initMotion(); document.querySelectorAll('[data-market]').forEach(s=>{s.value=localStorage.getItem('seyid_market')||'NG';s.onchange=()=>{localStorage.setItem('seyid_market',s.value);location.reload()}}); });
})();
