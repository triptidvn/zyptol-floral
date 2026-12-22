/* Zyptol Home: menu, countdown, cart, combo builder and form checks. No libraries. */
(() => {
  'use strict';
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const shop = JSON.parse($('#catalogue').textContent);
  const MAX = 24; // most bottles of one product, or copies of one combo
  const COMBO_MIN = 2;
  const COMBO_MAX = 12;

  /** Build an element: el('p', { class: 'x' }, 'text', child) */
  const el = (tag, attrs = {}, ...kids) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
      else if (v !== false && v != null) node.setAttribute(k, v);
    }
    node.append(...kids.filter((k) => k != null));
    return node;
  };
  const bottles = (n) => `${n} ${n === 1 ? 'bottle' : 'bottles'}`;
  const say = (text) => { $('#say').textContent = text; };
  const waLink = (text) => `https://wa.me/${shop.phone}?text=${encodeURIComponent(text)}`;
  const sum = (items) => Object.values(items).reduce((a, b) => a + b, 0);

  /* ---------- menu ---------- */
  const burger = $('.burger');
  const menu = $('#menu');
  const setMenu = (open) => {
    burger.setAttribute('aria-expanded', String(open));
    document.documentElement.classList.toggle('menu-open', open);
  };
  burger.addEventListener('click', () => setMenu(burger.getAttribute('aria-expanded') !== 'true'));
  menu.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (burger.getAttribute('aria-expanded') === 'true') { setMenu(false); burger.focus(); }
    else if (menu.contains(document.activeElement)) document.activeElement.blur(); // closes the Shop panel
  });
  matchMedia('(min-width: 1001px)').addEventListener('change', () => setMenu(false));

  /* ---------- countdown: the time carries +05:30, so it is the same instant everywhere ---------- */
  const timers = $$('[data-countdown]');
  if (timers.length) {
    const launch = Date.parse(timers[0].dataset.countdown);
    const draw = () => {
      const left = Math.max(0, launch - Date.now());
      const s = Math.ceil(left / 1000);
      const parts = { days: Math.floor(s / 86400), hours: Math.floor(s / 3600) % 24, minutes: Math.floor(s / 60) % 60, seconds: s % 60 };
      for (const t of timers) {
        $('dl', t).hidden = left === 0;
        if (left === 0) { t.classList.add('is-live'); $('.count-label', t).textContent = "We're live!"; continue; }
        for (const [unit, value] of Object.entries(parts)) $(`[data-unit="${unit}"]`, t).textContent = String(value).padStart(2, '0');
      }
      if (left > 0) setTimeout(draw, left % 1000 || 1000); // lines up with the true second each time
    };
    draw();
  }

  /* ---------- cart: kept in this browser only ---------- */
  const KEY = 'zyptol-cart';
  const clamp = (n, max = MAX) => Math.min(max, Math.max(1, Math.floor(Number(n)) || 1));
  const clean = (raw) => { // ignore anything damaged or no longer sold
    if (!Array.isArray(raw)) return [];
    return raw.flatMap((line) => {
      if (line && shop.products[line.slug]) return [{ slug: line.slug, qty: clamp(line.qty) }];
      if (line && line.items && typeof line.items === 'object') {
        const items = Object.fromEntries(Object.entries(line.items).filter(([k, n]) => shop.products[k] && n > 0).map(([k, n]) => [k, clamp(n, COMBO_MAX)]));
        if (sum(items) >= COMBO_MIN && sum(items) <= COMBO_MAX) return [{ items, qty: clamp(line.qty) }];
      }
      return [];
    });
  };
  let memory = [];
  const load = () => { try { memory = clean(JSON.parse(localStorage.getItem(KEY))); } catch { /* private mode: keep the copy in memory */ } return memory; };
  const save = (cart) => { memory = cart; try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch { /* as above */ } drawCart(); };
  const inOrder = (items) => Object.keys(shop.products).filter((k) => items[k]).map((k) => [k, items[k]]);
  const sign = (items) => JSON.stringify(inOrder(items));
  const total = (cart) => cart.reduce((n, l) => n + l.qty * (l.items ? sum(l.items) : 1), 0);

  const add = (slug, qty = 1) => {
    const cart = load();
    const found = cart.find((l) => l.slug === slug);
    if (found) found.qty = clamp(found.qty + qty); else cart.push({ slug, qty: clamp(qty) });
    save(cart);
  };
  const addCombo = (items) => {
    const cart = load();
    const found = cart.find((l) => l.items && sign(l.items) === sign(items));
    if (found) found.qty = clamp(found.qty + 1); else cart.push({ items: { ...items }, qty: 1 });
    save(cart);
  };

  const message = (cart, who = {}) => {
    const out = ['Hello Zyptol Home! I would like to pre-book:', ''];
    cart.forEach((l, i) => {
      if (l.slug) { const p = shop.products[l.slug]; out.push(`${i + 1}. ${p.name}, ${p.size} x ${l.qty}`); return; }
      out.push(`${i + 1}. Combo of ${sum(l.items)} x ${l.qty}`);
      for (const [k, n] of inOrder(l.items)) out.push(`   - ${shop.products[k].name}, ${shop.products[k].size} x ${n}`);
    });
    out.push('', `Total: ${bottles(total(cart))}`);
    if (who.name) out.push(`Name: ${who.name}`);
    if (who.city) out.push(`City / PIN: ${who.city}`);
    if (who.note) out.push(`Note: ${who.note}`);
    out.push('', 'Please confirm the price, availability and delivery.');
    return out.join('\n');
  };

  const stepper = (label, value, change) => el('div', { class: 'step', role: 'group', 'aria-label': label },
    el('button', { type: 'button', 'aria-label': 'One less', disabled: value <= 1 && '', onclick: () => change(value - 1, 'dec') }, '\u2212'),
    el('output', {}, String(value)),
    el('button', { type: 'button', 'aria-label': 'One more', disabled: value >= MAX && '', onclick: () => change(value + 1, 'inc') }, '+'));

  const drawer = $('#cart-drawer');
  const form = $('form[data-cart-foot]');

  function drawCart() {
    const cart = memory;
    const count = total(cart);
    $$('[data-cart-count]').forEach((b) => { b.textContent = count; b.hidden = !count; b.setAttribute('aria-label', bottles(count)); });
    $$('[data-cart-total]').forEach((b) => { b.textContent = bottles(count); });
    $$('[data-cart-foot]').forEach((f) => { f.hidden = !count; });
    $$('[data-cart-lines]').forEach((box, which) => {
      const change = (i, qty, part) => {
        const next = load(); next[i].qty = clamp(qty); save(next);
        const again = $$('.line-item', box)[i]; // keep the keyboard where it was
        const want = $$('.step button', again)[part === 'dec' ? 0 : 1];
        (want.disabled ? $('.step button:not([disabled])', again) : want).focus();
        say(`Quantity ${next[i].qty}`);
      };
      const drop = (i) => {
        const next = load(); next.splice(i, 1); save(next); say('Removed from cart');
        ($('.line-item .link', box) || $('a', box))?.focus();
      };
      box.replaceChildren(...(count ? cart.map((l, i) => {
        const p = l.slug && shop.products[l.slug];
        const name = p ? p.name : `Combo of ${sum(l.items)}`;
        const pic = el('div', { class: `line-pic ${p ? `c-${p.colour}` : 'is-combo'}` },
          ...(p ? [l.slug] : inOrder(l.items).map(([k]) => k)).map((k) => el('img', { src: shop.products[k].cut, alt: '' })));
        const about = p ? el('p', {}, `${p.size}, ${p.priceLabel.toLowerCase()}`)
          : el('ul', {}, ...inOrder(l.items).map(([k, n]) => el('li', {}, `${n} \u00d7 ${shop.products[k].name}`)));
        return el('article', { class: 'line-item' }, pic,
          el('div', { class: 'line-text' }, el('h3', {}, p ? el('a', { href: p.url }, name) : name), about,
            el('div', { class: 'line-act' }, stepper(`Quantity, ${name}`, l.qty, (q, part) => change(i, q, part)),
              el('button', { type: 'button', class: 'link', 'aria-label': `Remove ${name}`, onclick: () => drop(i) }, 'Remove'))));
      }) : [el('div', { class: 'empty' }, el('p', {}, 'Nothing here yet.'),
        el('p', {}, el('a', { class: 'btn', href: '/shop' }, 'See the five bottles'), ' ', el('a', { class: 'btn line', href: '/combos' }, 'Build a combo')))]));
    });
    if (form) {
      const who = Object.fromEntries([...new FormData(form)].map(([k, v]) => [k, v.trim()]));
      const text = message(cart, who);
      $('[data-cart-message]').textContent = text;
      $('[data-cart-wa]').href = waLink(text);
    }
  }
  if (form) { form.addEventListener('input', drawCart); form.addEventListener('submit', (e) => e.preventDefault()); }

  const openDrawer = () => { if (!drawer.open) drawer.showModal(); };
  drawer.addEventListener('click', (e) => { if (e.target === drawer || e.target.closest('[data-close]')) drawer.close(); });
  const onCartPage = !!$('[data-cart-page]');
  $$('[data-cart-open]').forEach((a) => a.addEventListener('click', (e) => {
    if (onCartPage || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault(); setMenu(false); openDrawer();
  }));
  addEventListener('storage', (e) => { if (e.key === KEY) { load(); drawCart(); } }); // another tab changed the cart
  addEventListener('pageshow', () => { load(); drawCart(); }); // back button

  /* ---------- product page quantity (page and phone bar stay the same) ---------- */
  let qty = 1;
  const qtyBoxes = $$('[data-step]').filter((s) => !s.closest('[data-pick]'));
  const setQty = (n) => {
    qty = clamp(n);
    qtyBoxes.forEach((s) => { $('output', s).textContent = qty; $('[data-dec]', s).disabled = qty <= 1; $('[data-inc]', s).disabled = qty >= MAX; });
    const now = $('.wa-now');
    if (now) now.href = waLink(message([{ slug: now.closest('[data-product]').dataset.product, qty }]));
  };
  if (qtyBoxes.length) {
    qtyBoxes.forEach((s) => s.addEventListener('click', (e) => { if (e.target.closest('[data-dec]')) setQty(qty - 1); if (e.target.closest('[data-inc]')) setQty(qty + 1); }));
    setQty(1);
  }

  document.addEventListener('click', (e) => {
    const one = e.target.closest('[data-add]');
    const many = e.target.closest('[data-add-set]');
    if (one) { const n = 'useQty' in one.dataset ? qty : 1; add(one.dataset.add, n); say(`${shop.products[one.dataset.add].name} added to cart`); openDrawer(); }
    if (many) { many.dataset.addSet.split(',').forEach((s) => add(s)); say('Added to cart'); openDrawer(); }
  });

  /* ---------- combo builder ---------- */
  const builder = $('[data-builder]');
  if (builder) {
    let items = {};
    const row = $('.crate-in');
    const render = () => {
      const n = sum(items);
      const ready = n >= COMBO_MIN;
      $$('[data-pick]').forEach((li) => {
        const v = items[li.dataset.pick] || 0;
        $('output', li).textContent = v;
        $('[data-dec]', li).disabled = v === 0;
        $('[data-inc]', li).disabled = n >= COMBO_MAX;
        li.classList.toggle('is-in', v > 0);
      });
      const want = inOrder(items).flatMap(([k, c]) => Array(c).fill(k)); // only new bottles drop in
      const have = [...row.children];
      const keep = {};
      have.forEach((img) => { const k = img.dataset.k; keep[k] = (keep[k] || 0) + 1; if (keep[k] > (items[k] || 0)) img.remove(); });
      want.forEach((k, i) => { if (row.children[i]?.dataset.k !== k) row.insertBefore(el('img', { src: shop.products[k].cut, alt: '', 'data-k': k, class: `h-${shop.products[k].colour}` }), row.children[i] || null); });
      row.style.setProperty('--n', Math.max(n, 5));
      $('.crate-empty').hidden = n > 0;
      $$('[data-crate-count]').forEach((c) => { c.textContent = bottles(n); });
      $('[data-crate-list]').replaceChildren(...inOrder(items).map(([k, c]) => el('li', {}, el('span', {}, `${c} \u00d7 ${shop.products[k].name}`),
        el('button', { type: 'button', class: 'link', 'aria-label': `Remove ${shop.products[k].name}`, onclick: () => { delete items[k]; render(); $('#crate-h').focus(); } }, 'Remove'))));
      $('[data-crate-note]').textContent = n === 0 ? 'Add at least two bottles.' : n === 1 ? 'Add one more to make a combo.' : n === COMBO_MAX ? 'The crate is full at twelve.' : '';
      $$('[data-add-combo]').forEach((b) => { b.disabled = !ready; });
      const wa = $('[data-combo-wa]');
      wa.hidden = !ready;
      if (ready) wa.href = waLink(message([{ items, qty: 1 }]));
      $$('[data-set]').forEach((b) => b.setAttribute('aria-pressed', String(sign(items) === sign(Object.fromEntries(shop.sets[b.dataset.set].map((s) => [s, 1]))))));
    };
    const useSet = (key) => { items = Object.fromEntries(shop.sets[key].map((s) => [s, 1])); render(); };
    builder.addEventListener('click', (e) => {
      const li = e.target.closest('[data-pick]');
      const set = e.target.closest('[data-set]');
      if (set) useSet(set.dataset.set);
      if (e.target.closest('[data-clear]')) { items = {}; render(); }
      if (!li) return;
      const k = li.dataset.pick;
      if (e.target.closest('[data-inc]') && sum(items) < COMBO_MAX) items[k] = (items[k] || 0) + 1;
      else if (e.target.closest('[data-dec]') && items[k]) { items[k] -= 1; if (!items[k]) delete items[k]; } else return;
      render();
    });
    $$('[data-add-combo]').forEach((b) => b.addEventListener('click', () => { addCombo(items); say('Combo added to cart'); items = {}; render(); openDrawer(); }));
    const start = new URLSearchParams(location.search).get('set'); // links such as /combos?set=kitchen
    if (Object.hasOwn(shop.sets, start)) useSet(start); else render();
  }

  /* ---------- enquiry forms: answers become a WhatsApp message here, nothing is sent to the website ---------- */
  const enquiry = $('form#form');
  if (enquiry) {
    const show = (field, text) => {
      const err = $('.err', field);
      const input = $('input:not([type=checkbox]), select, textarea', field);
      err.textContent = text; err.hidden = !text;
      if (input) { if (text) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid'); }
      return !text;
    };
    const check = (field) => {
      if ('checks' in field.dataset) return show(field, field.dataset.checks && !$('input:checked', field) ? 'Choose at least one.' : '');
      const input = $('input, select, textarea', field);
      return show(field, input.required && !input.value.trim() ? (input.tagName === 'SELECT' ? 'Choose one from the list.' : 'Please fill this in.') : '');
    };
    enquiry.addEventListener('submit', (e) => {
      e.preventDefault();
      const fields = $$('.field', enquiry);
      const bad = fields.filter((f) => !check(f));
      if (bad.length) { $('input, select, textarea', bad[0]).focus(); return; }
      const out = [enquiry.dataset.greeting, ''];
      for (const f of fields) {
        const value = 'checks' in f.dataset ? $$('input:checked', f).map((i) => i.value).join(', ') : $('input, select, textarea', f).value.trim();
        if (value) out.push(`${f.dataset.label}: ${value}`);
      }
      location.href = waLink(out.join('\n'));
    });
    enquiry.addEventListener('input', (e) => { const f = e.target.closest('.field'); if (!$('.err', f).hidden) check(f); });
  }

  /* ---------- sorting in the shop ---------- */
  const cards = $$('.shop-grid .card');
  $('#sort')?.addEventListener('change', (e) => {
    const name = (c) => $('.card-name', c).textContent;
    const order = e.target.value === 'name' ? [...cards].sort((a, b) => name(a).localeCompare(name(b))) : cards;
    $('.shop-grid').prepend(...order);
  });
})();
