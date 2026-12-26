"""Sinov uchun soxta serverlar: ikkala chipta sayti va Telegram. Haqiqiy saytga ham, Telegramga ham hech narsa ketmaydi.

Sahifalar haqiqiy saytlarning tuzilishini takrorlaydi (sinflar, maydonlar, so'rovlar: 2026-12-25 da ko'rib chiqilgan).
"""
from __future__ import annotations

import asyncio
import base64
import json
import re
from datetime import datetime, timedelta

from aiohttp import web

AVTO_HTML = """<!doctype html><meta charset=utf-8><div id=app></div><script>
const api = (m, u, b) => fetch(u, {method: m, headers: {'content-type': 'application/json', authorization: 'Bearer ' + (localStorage.getItem('auth_token') || '')},
  body: b ? JSON.stringify(b) : undefined}).then(async r => ({status: r.status, data: await r.json().catch(() => ({}))}));
const app = document.querySelector('#app');
const go = async (path) => { history.pushState(null, '', path); await render(); };
app.__vue_app__ = {config: {globalProperties: {$router: {push: go}}}};
async function render() {
  const p = location.pathname.split('/').filter(Boolean);
  app.innerHTML = '';
  if (p[0] === 'trips') { app.innerHTML = '<h1>Reyslar</h1>'; api('POST', '/api/api-trips', {from: p[1], to: p[2], date: p[3]}); }
  if (p[0] === 'login') {
    app.innerHTML = `<form><input class="at-input__control" type="email"><input class="at-input__control" type="password">
      <button class="at-btn at-btn--primary at-btn--lg at-btn--block" type="submit">Войти</button><button type=button class="at-btn at-btn--secondary at-btn--md at-btn--block">SMS</button></form>`;
    app.querySelector('form').onsubmit = async (e) => { e.preventDefault(); const [a, b] = app.querySelectorAll('input');
      const r = await api('POST', '/api/v2/web/login', {email: a.value, password: b.value});
      if (r.status === 200) { localStorage.setItem('auth_token', r.data.data.token); go(new URLSearchParams(location.search).get('redirect') || '/'); }
      else if (r.data.data && r.data.data.captcha_required) app.insertAdjacentHTML('beforeend', '<img class="at-auth__captcha_img" style="width:160px;height:60px;display:block" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=">'); };
  }
  if (p[0] === 'tickets') {
    api('POST', '/api/clear-on-process', {trip_id: +p[4]});
    const r = await api('GET', `/api/bus/${p[1]}/${p[2]}/${p[4]}`); const d = r.data.data; let mine = [];
    const taken = [...d.reserved_seats, ...d.trip_data.sold_seats];
    app.innerHTML = '<div class=map></div><button class="at-btn at-btn--primary at-btn--lg at-btn--disabled" type=button disabled><span>Далее</span></button>' +
      '<div class=swal style="position:fixed;inset:0;background:#0008"><button type=button class="swal2-confirm swal2-styled">Согласен</button><button type=button class="swal2-cancel">Не согласен</button></div>';
    app.querySelector('.swal2-confirm').onclick = () => app.querySelector('.swal').remove();
    const next = app.querySelector('.at-btn--primary');
    for (const s of d.all_seats) {
      const e = document.createElement('div'); e.className = (taken.includes(s.seat_number) ? 'busy' : 'empty') + ' seat_chair';
      e.innerHTML = `<div class=seat_inner><span class=seat_chair_number>${s.seat_number}</span></div>`;
      e.onclick = async () => { if (taken.includes(s.seat_number)) return;
        if (!localStorage.getItem('auth_token')) return go('/login?redirect=' + location.pathname);
        const r = await api('POST', '/api/v2/web/choose-api-seat', {api_id: +p[5], trip_id: +p[4], seat: s.seat_number});
        if (r.data.data && r.data.data.status) { mine.push(s.seat_number); e.className = 'chosen seat_chair'; next.disabled = false; next.classList.remove('at-btn--disabled'); } };
      app.querySelector('.map').append(e);
    }
    next.onclick = () => {
      app.innerHTML = `<h2>Оформление заказа</h2>
        <label class=at-radio><input class="at-radio__input" style="opacity:0;position:absolute" type=radio name=nd-gender0 value=1 checked><span class=at-radio__mark></span><span>Мужской</span></label>
        <label class=at-radio><input class="at-radio__input" style="opacity:0;position:absolute" type=radio name=nd-gender0 value=2><span class=at-radio__mark></span><span>Женский</span></label>
        <input id=nd-name0 class=at-field__control maxlength=40><input id=nd-passport-number0 class=at-field__control maxlength=15>
        <input id=nd-birth-date0 class=at-field__control type=tel maxlength=10><input id=nd-tel0 class=at-field__control type=tel maxlength=16><input id=nd-email0 class=at-field__control type=email>
        <button class="at-btn at-btn--primary at-btn--lg" type=button><span>Оплата</span></button>`;
      app.querySelector('button').onclick = async () => { const v = (i) => document.getElementById(i).value;
        const r = await api('POST', '/api/order', {trip_id: +p[4], from: 149, to: 1, passengers: [{seat_number: mine[0], full_name: v('nd-name0'), passport_number: v('nd-passport-number0'),
          birth_date: v('nd-birth-date0').replace(/-/g, ''), phone: v('nd-tel0'), email: v('nd-email0'), gender: +document.querySelector('[name=nd-gender0]:checked').value}]});
        if (r.status === 200) go(`/payments/${p[1]}/${p[2]}/${p[3]}/${r.data.data.order_id}/${p[5]}`); };
    };
  }
  if (p[0] === 'payments') { const r = await api('GET', '/api/order-data?order_id=' + p[4]); app.innerHTML = '<h1>Оплата</h1>' + JSON.stringify(r.data); }
  if (p[0] === 'faq') app.innerHTML = '<h1>FAQ</h1>';
}
render();
</script>"""

RAIL_HTML = """<!doctype html><meta charset=utf-8><style>.d-none{display:none}</style><div id=root></div><div id="toast-container"></div><script>
const root = document.querySelector('#root');
const api = (m, u, b) => fetch(u, {method: m, headers: {'content-type': 'application/json', authorization: 'Bearer ' + (sessionStorage.getItem('token') || ''), 'captcha-response': sessionStorage.getItem('captcha') || ''},
  body: b ? JSON.stringify(b) : undefined}).then(async r => ({status: r.status, data: await r.json().catch(() => ({}))}));
const go = (p) => { history.pushState(null, '', p); render(); };
addEventListener('popstate', render);
const toast = (x) => { document.querySelector('#toast-container').innerHTML = `<div class="ngx-toastr toast-error"><div class=toast-message>${x}</div></div>`; };
let started = false;      // saytda buni WebSocket xabari aytadi (PAYMENT_STARTED): faqat joyni band qilgan varaqqa keladi
async function render() {
  const p = location.pathname.replace('/uz', ''), q = new URLSearchParams(location.search);
  if (p === '/pages/how-to-buy' || p === '/home') { root.innerHTML = '<h1>Sayt</h1>'; return; }
  if (p === '/auth/login') {
    sessionStorage.removeItem('token');
    root.innerHTML = `<div class=tabs><button type=button>TELEFON</button><button type=button id=mail>Pochta</button></div><form class=login__form><input formcontrolname=phone><input formcontrolname=password type=password><button type=submit>KIRISH</button></form>`;
    document.querySelector('#mail').onclick = () => { document.querySelector('[formcontrolname=phone]').outerHTML = '<input formcontrolname=email>'; };
    const check = () => api('POST', '/api/soxta/check').then(r => sessionStorage.setItem('captcha', r.data));      // Google'ning ko'rinmas tekshiruvi o'rnida
    check();
    document.querySelector('form').onsubmit = async (e) => { e.preventDefault(); const login = (document.querySelector('[formcontrolname=email]') || document.querySelector('[formcontrolname=phone]')).value;
      const r = await api('POST', '/api/v1/auth/login', {login, password: document.querySelector('[formcontrolname=password]').value}); check();
      if (r.status !== 200) return toast(r.data.errors[0].messageUz);
      sessionStorage.setItem('token', r.data.token); sessionStorage.setItem('userId', r.data.userId); go('/uz' + (q.get('redirectURL') || '/home')); };
    return;
  }
  if (p === '/pages/controller') {
    const [d, m, y] = q.get('date').split('.');
    const r = await api('POST', '/api/v3/handbook/trains/list', {directions: {forward: {date: `${y}-${m}-${d}`, depStationCode: q.get('f'), arvStationCode: q.get('t')}}});
    if (r.status >= 400) return;
    sessionStorage.setItem('trip', JSON.stringify({date: q.get('date'), f: q.get('f'), t: q.get('t'), number: q.get('number')}));
    return go(q.get('number') ? '/uz/pages/cars-page' : '/uz/pages/trains-page');
  }
  if (p === '/pages/trains-page') { root.innerHTML = '<h1>Poyezdlar</h1>'; return; }
  if (p.startsWith('/pages/cancel-order/')) {      // kirmagan odamga ham ochiladi: bank sahifasidagi "Закрыть" shu yerga olib keladi
    root.innerHTML = ''; await api('POST', '/api/v3/universal-orders/cancel', {orderId: p.split('/').pop(), webCustomer: {id: sessionStorage.getItem('userId') || ''}, cashierOperator: null});
    return go('/uz/home');
  }
  if (!sessionStorage.getItem('token')) return go('/uz/auth/login?redirectURL=' + p);
  if (p === '/pages/cars-page') return cars(JSON.parse(sessionStorage.getItem('trip')));
  if (p === '/pages/confirm-page') {
    if (sessionStorage.getItem('hamkorBankWebViewActive')) { api('POST', '/api/v1/hamkorbank-web-view/callback-status', {id: sessionStorage.getItem('hamkorBankWebViewActive')}); sessionStorage.removeItem('hamkorBankWebViewActive'); }
    const back = q.get('from') === 'stripe-web-payment';
    if (back) { sessionStorage.setItem('orderId', q.get('orderId')); history.replaceState(null, '', location.pathname); }
    const r = await api('GET', '/api/order/' + sessionStorage.getItem('orderId'));
    if (r.status === 401) return go('/uz/auth/login?redirectURL=/pages/confirm-page');
    root.innerHTML = `<h2>Buyurtmani tasdiqlash</h2><div>buyurtma bekor bo'lgunicha</div><div>${r.data.left}</div><div>Narxi ${r.data.price.toLocaleString('ru').replace(/\\u00a0/g, ' ')} so’m</div>
      <div class="fixed-footer mobile" style="display:none"><button class="btn btn-primary">Tasdiqlash</button></div><div class=fixed-footer><button class="btn btn-cancel">Bekor qilish</button><button class="btn btn-primary" id=confirm>Tasdiqlash</button></div>`;
    document.querySelector('#confirm').onclick = pick;
    if (back) pick();
    return;
  }
  if (p === '/pages/payment') return payment();
  if (p === '/pages/status-check') {      // bankdan qaytgan odam shu yerda kutadi, sayt esa to'lovni bankdan so'raydi
    root.innerHTML = "<h2>To'lov amalga oshirilmoqda.</h2>";
    addEventListener('beforeunload', (e) => { e.preventDefault(); e.returnValue = 'x'; });
    const id = sessionStorage.getItem('hamkorBankWebViewActive');
    if (id) { const r = await api('POST', '/api/v1/hamkorbank-web-view/callback-status', {id}); sessionStorage.removeItem('hamkorBankWebViewActive');
      if (r.data.data === 'PAID') setTimeout(() => go('/uz/pages/current-order/' + sessionStorage.getItem('orderId')), 700); }
    return;
  }
  if (p.startsWith('/pages/current-order/')) { root.innerHTML = '<h1>Chipta tayyor</h1>'; return; }
  if (p === '/cabinet/orders') return cabinet(3);
}
async function pick() {     // "Buyurtmani rasmiylashtirish" oynasi
  const names = {'U/H': 'Shaxsiy', 'OctoBankFC': 'Xalqaro', 'Korporativ': 'Korporativ', 'V/M': 'Trainhub.io / Stripe'}, id = sessionStorage.getItem('paymentId'); let has = Object.keys(names);
  if (id) { const list = (await api('POST', '/api/v3/payment-type/list', {paymentId: id})).data, all = list.flatMap(x => x.paymentTypes);
    has = ['Korporativ', list.some(x => x.cardType === 'NATIONAL_CURRENCY') && 'U/H', all.includes('OctoBankFC') && 'OctoBankFC', all.includes('StripeIntegration') && 'V/M']; }
  const box = document.createElement('div'); box.className = 'card-type-modal-custom'; box.style = 'position:fixed;inset:0;background:#fff';
  box.innerHTML = '<div class=card-type-modal>' + Object.keys(names).filter(k => has.includes(k)).map(k => `<button type=button role=radio class=card-type-card data-type="${k}"><div class=card-type-card__title>${names[k]}</div></button>`).join('') +
    `<div class=card-type-modal__consent><input type=checkbox id=cardTypeConfirm class="checkbox-input d-none"><label for=cardTypeConfirm class=checkbox-rect style="display:inline-block;width:20px;height:20px"></label>
     <div class=card-type-modal__consent-text><span>Men</span> <a href="/uz/pages/public-policy">Ommaviy ofertasini</a> <span>qabul qilaman.</span></div></div>
     <button type=button class=card-type-modal__cancel>Bekor qilish</button><button type=button class=card-type-modal__submit disabled>to'lash</button></div>`;
  document.body.append(box); let type = ''; const mark = box.querySelector('#cardTypeConfirm'), send = box.querySelector('.card-type-modal__submit');
  const check = () => { send.disabled = !(type && mark.checked); };
  box.querySelectorAll('.card-type-card').forEach(e => e.onclick = () => { type = e.dataset.type; mark.checked = false; check(); });
  mark.onchange = check;
  send.onclick = () => { sessionStorage.setItem('selectedCardType', type); box.remove(); go('/uz/pages/payment'); };
}
async function payment() {
  const id = sessionStorage.getItem('orderId'), paymentId = sessionStorage.getItem('paymentId'), card = sessionStorage.getItem('selectedCardType'), kept = JSON.parse(sessionStorage.getItem('paymentTypesSnapshot') || 'null');
  root.innerHTML = 'yuklanmoqda...';
  if (!paymentId || !(started || (kept && kept.orderId === id))) return;     // boshqa varaqda saytning o'zi ham shu yerda to'xtab qoladi
  const list = (await api('POST', '/api/v3/payment-type/list', {paymentId})).data;
  const type = card === 'U/H' ? list.find(x => x.cardType === 'NATIONAL_CURRENCY').paymentTypes[0] : card === 'V/M' ? 'StripeIntegration' : card === 'Korporativ' ? 'HamkorbankWebView' : card;
  const r = await api('POST', '/api/v1/payment/select-payment-type', {id, paymentId, type});
  if (r.status !== 200) return toast("To'lov turi tanlanmadi");
  if (type === 'Payme') { root.innerHTML = '<app-payme><input formcontrolname=cardNumber></app-payme>'; return; }      // kartani saytning ichida so'raydi
  if (type === 'HamkorbankWebView') {
    sessionStorage.setItem('hamkorBankWebViewActive', r.data.id);
    const w = await api('POST', '/api/v1/hamkorbank-web-view/prepare-payment', {id: r.data.id, failedUrl: `${location.origin}/uz/pages/cancel-order/${id}`, successUrl: `${location.origin}/uz/pages/status-check`});
    if (w.status === 200) window.open(w.data.payUrl, '_self');
    return;
  }
  const a = document.createElement('a');
  a.href = type === 'StripeIntegration' ? `https://buy.trainhub.example/pages/stripe-web-payment/7/${id}/${r.data.id}?returnUrl=${encodeURIComponent(location.origin + '/uz/pages/confirm-page')}` : `https://pay.octo.example/pay/${id}`;
  a.click();
}
async function cabinet(length) {
  const r = await api('POST', '/api/v3/query/orders/list', {page: 0, length});
  if (r.status === 401) return go('/uz/auth/login?redirectURL=/cabinet/orders');
  root.innerHTML = '<div class=orders>' + r.data.data.map(o => o.finalStatus === 'RESERVATION_PROCESSING' ? '<div class="order order-not-finished">Sizning chiptangiz shakllanmoqda</div>' :
    `<div class=order><div class=order-card><h4 class=order-h4>Buyurtma: <span>${o.orderId}</span></h4><div class=btns><button class="btn btn-action">Chiptalar</button><button class="btn btn-primary" data-id="${o.orderId}">Yuklash</button><button class="btn btn-action-light">E-check</button></div></div></div>`).join('') +
    '</div><label><select>' + [3, 5, 10, 20, 30, 40, 50].map(n => `<option value=${n} ${n === length ? 'selected' : ''}>${n}</option>`).join('') + '</select></label>';
  document.querySelector('select').onchange = (e) => cabinet(+e.target.value);
  document.querySelectorAll('[data-id]').forEach(b => b.onclick = async () => { const file = (await api('GET', `/api/v1/document/${b.dataset.id}/pdf`)).data;
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([Uint8Array.from(atob(file), c => c.charCodeAt(0))], {type: 'application/pdf'})); a.download = 'chipta.pdf'; a.click(); });
}
async function cars(trip) {
  root.innerHTML = 'yuklanmoqda';
  const discounts = (await api('POST', '/api/v2/discounts/available', {})).data;
  const r = await api('POST', '/api/v1/handbook/trains', {depStationCode: trip.f, arvStationCode: trip.t, depDate: trip.date, trainNumber: trip.number});
  if (r.status === 401) return go('/uz/auth/login?redirectURL=/pages/cars-page');
  const list = r.data.data.train.carGroup.flatMap(g => g.cars.map(c => ({...c, tariff: g.tariff, kind: g.typeShow}))); let car = null, seat = null, form = {};
  root.innerHTML = '<div class=cars></div><div class=view-toggle><button class="view-toggle__item view-toggle__item--active">Sxema</button><button class=view-toggle__item>Ro\\'yxat</button></div><div class=places></div><button class="btn btn-primary" disabled>Davom etish</button>';
  const next = [...document.querySelectorAll('button')].pop();
  list.forEach((c, i) => { const e = document.createElement('div'); e.className = 'cars__card'; e.innerHTML = `<div><strong>${c.number}</strong><span> vagon</span></div><div class=fs-big><strong>${c.places.length}</strong><span> joy</span></div><div><strong>${c.tariff}</strong> soʻmdan</div>`;
    e.onclick = () => { car = c; seat = null; next.disabled = true; document.querySelectorAll('.cars__card').forEach(x => x.classList.remove('active')); e.classList.add('active'); places(false); }; document.querySelector('.cars').append(e); });
  const places = (asList) => { const box = document.querySelector('.places'); box.innerHTML = '';
    if (asList) for (const n of car.places) { const b = document.createElement('button'); b.type = 'button'; b.className = 'seat-list__item'; b.innerHTML = `<span class=seat-list__number>${n}</span>`;
      b.onclick = () => { seat = n; b.classList.add('seat-list__item--selected'); next.disabled = false; }; box.append(b); } };
  document.querySelectorAll('.view-toggle__item')[1].onclick = () => places(true);
  next.onclick = () => {
    root.innerHTML = `<form class="form__body passenger__form"><input formcontrolname=lastname><input formcontrolname=firstname><input formcontrolname=midname><input formcontrolname=birthDay placeholder="KK/OO/YYYY">
      <div class=gender><div class=gender__man>Erkak</div><div class=gender__woman>Ayol</div></div>
      <ng-select formcontrolname=docType style="display:block"><span class=ng-value-label>O'zbekiston passporti</span></ng-select><input formcontrolname=doc></form>
      ${discounts.includes('STUDENT') ? '<div class=insurance__agreement><label class=agreement__label><input type=radio disabled class="checkbox-input d-none"><span class=student__text>Men talabaman (talabalar uchun chegirma mavjud)</span></label></div>' : ''}
      <button class="btn btn-remove" type=button>O'chirish</button><button class="btn btn-primary" type=button disabled id=reserve>Joylarni band qilish</button>`;
    const f = document.querySelector('form'), v = (n) => f.querySelector(`[formcontrolname=${n}]`).value, button = document.querySelector('#reserve'); form = {kind: 'ПУ'};
    const check = () => { button.disabled = !(v('lastname').length > 1 && v('firstname').length > 1 && /^\\d\\d\\/\\d\\d\\/\\d{4}$/.test(v('birthDay')) && form.sex && /^[A-Z]{2}\\d{7}$/.test(v('doc'))); };
    f.oninput = check;
    f.querySelector('.gender__man').onclick = (e) => { form.sex = 'M'; e.target.classList.add('active'); check(); };
    f.querySelector('.gender__woman').onclick = (e) => { form.sex = 'F'; e.target.classList.add('active'); check(); };
    f.querySelector('ng-select').onclick = () => { if (document.querySelector('.ng-option')) return; document.body.insertAdjacentHTML('beforeend', '<div class=dd><div class=ng-option>O\\'zbekiston passporti</div><div class=ng-option>Shaxsni tasdiqlovchi hujjat (UZ)</div></div>');
      document.querySelectorAll('.ng-option')[1].onclick = () => { form.kind = 'УЛ'; document.querySelector('.dd').remove(); }; };
    const st = document.querySelector('.student__text');
    if (st) st.onclick = () => { if (button.disabled) return toast("Shaklni to'ldiring");
      document.body.insertAdjacentHTML('beforeend', '<div class=modal-layer style="position:fixed;inset:0;background:#fff"><div class=modal-content><h2 class=modal-heading>JSHSHIR-ni kiriting</h2><input type=text class=modal-input><button class=modal-send>Yuborish</button></div></div>');
      document.querySelector('.modal-send').onclick = async () => { const pinfl = document.querySelector('.modal-input').value;
        const r = await api('POST', '/api/v2/privileged-users/check', {pinfl, docId: v('doc'), discountType: 'STUDENT'}); if (r.status === 200) form.pinfl = pinfl;
        document.querySelector('.modal-content').innerHTML = `<p>${r.status === 200 ? 'Tasdiqlandi' : r.data.error[0].message.uz}</p><button class=modal-send>Davom etish</button>`;
        document.querySelector('.modal-send').onclick = () => document.querySelector('.modal-layer').remove(); }; };
    button.onclick = async () => { button.disabled = true;
      const r = await api('POST', '/api/v3/universal-orders/reserve', {trainNumber: trip.number, carNumber: car.number, seatsRange: `${seat}-${seat}`, fullName: `${v('lastname')} ${v('firstname')} ${v('midname')}`.trim(),
        birthday: v('birthDay'), gender: form.sex, documentType: form.kind, documentId: v('doc'), referenceDocument: form.pinfl || ''});
      if (r.status !== 200) return toast(r.data.message.uz);
      sessionStorage.setItem('orderId', r.data.response); sessionStorage.setItem('paymentId', r.data.response + '_PAYMENT'); started = true; setTimeout(() => go('/uz/pages/confirm-page'), 300); };
  };
}
render();
</script>"""


HOLDING = "RESERVATION_PROCESSING"      # to'lanmagan bron ham, chiptasi tayyorlanayotgani ham hisobda shu holatda turadi


class Sites:
    """avtoticket.uz va eticket.uzrailpass.uz o'rnida. Sinov davomida joylar shu yerda o'zgartiriladi."""

    def __init__(self):
        self.logins = {"bron@example.com": "maxfiy1", "+998901112233": "poyezd1"}
        self.log: list[tuple[str, dict]] = []           # bron so'rovlari
        self.bus: dict[str, list[dict]] = {}            # kun -> reyslar
        self.free: dict[int, list[int]] = {}            # avtobus reysi -> bo'sh joylar
        self.trains: dict[str, list[dict]] = {}         # kun -> poyezdlar
        self.places: dict[str, dict] = {}               # poyezd raqami -> vagonlar
        self.orders: dict[str, dict] = {}
        self.limit = 1                                  # poyezd sayti: bitta hisobda bir vaqtda nechta to'lanmagan bronga ruxsat bor
        self.busy_seats: set[int] = set()               # bosilsa, "boshqa odam oldi" deb javob beradigan joylar
        self.students = {"31506995550012"}
        self.expired = False                            # True: sayt hisobdan chiqarib yuborgan
        self.captcha = False
        self.checks: set[str] = set()                   # ko'rinmas tekshiruvning hali ishlatilmagan natijalari
        self.stale = 0                                  # keyingi shuncha natija eskirgan bo'lib chiqadi
        self.robot = False                              # tekshiruv botni robot deb hisoblayapti
        self.kick = 0                                   # keyingi shuncha so'rovga sayt "hisobdan chiqqansiz" deydi
        self.calls: list[str] = []
        self.delay = 0.0                                # sayt sekin javob beryapti
        self.national = ["Payme", "HamkorbankWebView"]  # Uzcard/Humo: haqiqiy sayt har so'ralganda shulardan bittasini beradi
        self.foreign = ["StripeIntegration"]            # Visa/Mastercard ("OctoBankFC" ham bo'lishi mumkin)
        self.asked = 0
        self.hamkor = True                              # "Korporativ" (Hamkorbank sahifasi) ishlayapti; oynada u doim ko'rinib turadi
        self.drop = False                               # to'lov usuli rad etilganda sayt hisobdan ham chiqarib yuboradi
        self.chosen: dict[str, str] = {}                # tanlangan to'lov raqami -> buyurtma
        self.paid_at_bank: set[str] = set()             # Hamkorbank sahifasida to'langan, lekin sayt hali bilmaydi
        self.broken = False                             # "Faol chiptalar" ochilmayapti (server xatosi)
        self.older = 0                                  # hisobda bizniki emas, keyinroq olingan yana nechta chipta bor

    def bus_trip(self, day: str, tid: int, hour: int, free: list[int], redirect: str = "") -> None:
        self.free[tid] = free
        self.bus.setdefault(day, []).append({"id": tid, "api_id": 0, "trip_date": day, "departure_at": f"{day} {hour:02}:00:00", "arrive_at": f"{day} {hour:02}:00:00",
                                             "price": 205000, "bus_model_name": "YUTONG 51", "seats": 51, "route_name_uz": "Toshkent - Termiz", "redirect_url": redirect or None})

    def train(self, day: str, number: str, clock: str, groups: list[tuple[str, int, dict[str, list[int]]]]) -> None:
        """groups: [(turi, narxi, {vagon: [bo'sh joylar]})]"""
        d = datetime.fromisoformat(f"{day}T{clock}")
        self.trains.setdefault(day, []).append({"number": number, "brand": "Yo'lovchi", "departureDate": f"{d:%d.%m.%Y %H:%M}", "arrivalDate": f"{d + timedelta(hours=11):%d.%m.%Y %H:%M}"})
        self.places[f"{day}|{number}"] = groups

    @staticmethod
    def _detail(kind: str, seats: list[int]) -> dict:
        side = [n for n in seats if kind == "Plaskartli" and n > 36]
        main = [n for n in seats if n not in side]
        if kind not in ("Plaskartli", "Kupe"):
            return {"down": 0, "up": 0, "lateralDn": 0, "lateralUp": 0}
        return {"down": sum(n % 2 for n in main), "up": sum(1 - n % 2 for n in main), "lateralDn": sum(n % 2 for n in side), "lateralUp": sum(1 - n % 2 for n in side)}

    def _signed(self, request) -> bool:
        if self.kick:
            self.kick -= 1
            return False
        return not self.expired and request.headers.get("authorization", "").startswith("Bearer tok-")

    def app(self) -> web.Application:
        app = web.Application()
        app.router.add_route("*", "/{path:.*}", self.handle)
        return app

    async def handle(self, request: web.Request) -> web.Response:
        path = "/" + request.match_info["path"]
        if not path.startswith("/api/"):
            return web.Response(text=RAIL_HTML if path.startswith("/uz") else AVTO_HTML, content_type="text/html")
        body = await request.json() if request.can_read_body else {}
        self.calls.append(path)
        await asyncio.sleep(self.delay)
        ok = lambda data, status=200: web.json_response(data, status=status)
        # --- avtobus
        if path == "/api/api-trips":
            first = datetime.fromisoformat(body["date"]).date() - timedelta(days=1)
            days = [(first + timedelta(days=n)).isoformat() for n in range(5)]
            trips = lambda d: [x | {"sold_seats": 51 - len(self.free[x["id"]])} for x in self.bus.get(d, [])]
            return ok({"errors": None, "data": [{"name": d, "trips": trips(d) if 0 < i < 4 else []} for i, d in enumerate(days)]})
        if m := re.fullmatch(r"/api/bus/\d+/\d+/(\d+)", path):
            free = self.free[int(m[1])]
            return ok({"errors": None, "data": {"all_seats": [{"seat_number": n} for n in range(1, 52)], "reserved_seats": [],
                                                "trip_data": {"sold_seats": [n for n in range(1, 52) if n not in free]}}})
        if path == "/api/v2/web/login":
            if self.captcha:
                return ok({"errors": "captcha", "data": {"captcha_required": True}}, 422)
            good = self.logins.get(body["email"]) == body["password"]
            return ok({"data": {"token": "tok-bus", "user": {"uuid": "u"}}} if good else {"errors": "Login xato", "data": None}, 200 if good else 401)
        if path == "/api/v2/web/choose-api-seat":
            if not self._signed(request):
                return ok({"message": "Unauthenticated"}, 401)
            return ok({"errors": None, "data": {"status": body["seat"] not in self.busy_seats, "on_process": body["seat"] in self.busy_seats}})
        if path == "/api/order":
            p = body["passengers"][0]
            self.log.append(("bus", body))
            if not re.fullmatch(r"[A-Za-z' ]{2,40}", p["full_name"]) or not re.fullmatch(r"\+\d{12}", p["phone"]):
                return ok({"errors": {"message": "Ma'lumot noto'g'ri", "fields": {}}}, 422)
            self.orders["f1f73680-aaaa"] = {"paid": False}
            self.free[body["trip_id"]].remove(p["seat_number"])
            return ok({"errors": None, "data": {"order_id": "f1f73680-aaaa", "amount": 205000}})
        if path == "/api/order-data":
            order = self.orders.get(request.query["order_id"], {"paid": False})
            return ok({"errors": None, "data": {"expiry_seconds": 598, "paid": order["paid"], "order_data": {"state": 1}}})
        # --- poyezd
        if path == "/api/soxta/check":
            await asyncio.sleep(0.8)
            if self.stale or self.robot:
                self.stale = max(0, self.stale - 1)
                return ok(f"eski-{len(self.calls)}")
            self.checks.add(check := f"yangi-{len(self.calls)}")
            return ok(check)
        if path == "/api/v1/auth/login":
            wrong = lambda message, field, text, status: ok({"message": message, "errors": [{"field": field, "value": "", "messageRu": "-", "messageUz": text, "messageEn": "-"}]}, status)
            check = request.headers.get("captcha-response")
            if check not in self.checks:
                return wrong("Validation error", "recaptcha", "Robot emasligingizni tasdiqlab bo'lmadi. Iltimos, qaytadan urinib ko'ring.", 400)
            self.checks.remove(check)
            if self.logins.get(body["login"]) != body["password"]:
                return wrong("User login error!", "password", "Noto'g'ri parol!", 401)
            return ok({"token": "tok-rail", "userId": "7"})
        if path == "/api/v3/handbook/trains/list":
            f, out = body["directions"]["forward"], []
            for x in self.trains.get(f["date"], []):
                groups = self.places[f"{f['date']}|{x['number']}"]
                cars = [{"type": kind, "freeSeats": sum(map(len, cars.values())), "tariffs": [{"tariff": price}],
                         "seatDetail": self._detail(kind, [n for c in cars.values() for n in c])} for kind, price, cars in groups]
                out.append(x | {"cars": [c for c in cars if c["freeSeats"]]})
            return ok({"data": {"directions": {"forward": {"trains": out}} if out else {}}, "error": None})
        if path == "/api/v2/discounts/available":
            return ok(["STUDENT", "CHILD_FROM_5_TO_10"])
        if path == "/api/v1/handbook/trains":
            if not self._signed(request):
                return ok({"error": "auth"}, 401)
            day = datetime.strptime(body["depDate"], "%d.%m.%Y").date().isoformat()
            groups = self.places[f"{day}|{body['trainNumber']}"]
            return ok({"data": {"train": {"number": body["trainNumber"], "carGroup": [
                {"typeShow": kind, "tariff": price, "cars": [{"number": c, "places": seats} for c, seats in cars.items() if seats]}
                for kind, price, cars in groups if any(cars.values())]}}, "error": None})
        if path == "/api/v2/privileged-users/check":
            if body["pinfl"] in self.students:
                return ok({"data": {"message": {"uz": "Siz talabasiz"}}, "error": None})
            return ok({"error": [{"code": 1, "field": "pinfl", "message": {"uz": "Talabalar ro'yxatida topilmadi", "ru": "-", "en": "-"}}]}, 400)
        if path == "/api/v3/universal-orders/reserve":
            if sum(x.get("state") == HOLDING for x in self.orders.values()) >= self.limit:
                return ok({"messageLevel": "VALIDATION", "code": 409, "message": {"uz": "Sizda to‘lanmagan faol bron mavjud. Avval uni to‘lang yoki bekor qiling."},
                           "parameters": {"riskCode": "RISK_ACTIVE_LIMIT", "maximumActiveReservations": self.limit}, "response": None}, 409)
            self.log.append(("train", body))
            seat = int(body["seatsRange"].split("-")[0])
            for groups in self.places.values():
                for _, price, cars in groups:
                    if seat in cars.get(body["carNumber"], []):
                        cars[body["carNumber"]].remove(seat)
                        order = f"UO{sum(x.startswith('UO') for x in self.orders) + 1}"
                        self.orders[order] = {"price": price // 2 if body["referenceDocument"] else price, "left": "11:40", "state": HOLDING, "type": ""}
                        return ok({"code": 200, "response": order, "message": None})
            return ok({"message": {"uz": "Joy band"}}, 400)
        if path == "/api/v3/universal-orders/cancel":
            if self.broken:
                return ok({"error": "server"}, 500)
            self.orders[body["orderId"]]["state"] = "RESERVATION_CANCELLED"
            return ok({"code": 200, "response": None})
        if path.startswith("/api/order/"):
            return ok(self.orders[path.rsplit("/", 1)[1]] if self._signed(request) else {}, 200 if not self.expired else 401)
        if path == "/api/v3/payment-type/list":
            self.asked += 1
            now = [self.national[self.asked % len(self.national)]]
            return ok([{"cardType": kind, "paymentTypes": x} for kind, x in (("FOREIGN_CURRENCY", self.foreign), ("NATIONAL_CURRENCY", now)) if x])
        if path == "/api/v1/payment/select-payment-type":
            known = ["Payme", *self.foreign, *["HamkorbankWebView"] * self.hamkor]
            if not self._signed(request) or body["paymentId"] != f"{body['id']}_PAYMENT" or body["type"] not in known:
                self.expired = self.expired or self.drop
                return ok({"error": "bad"}, 400)
            self.orders[body["id"]]["type"] = body["type"]
            self.chosen[sid := f"S{len(self.chosen) + 1}"] = body["id"]
            return ok({"id": sid})
        if path == "/api/v1/hamkorbank-web-view/prepare-payment":
            good = self._signed(request) and body["id"] in self.chosen and body["successUrl"].endswith("/uz/pages/status-check")
            return ok({"payUrl": f"https://acq-invoice.hamkor.example/?inv_type=4&key={body['id']}"} if good else {"error": "bad"}, 200 if good else 400)
        if path == "/api/v1/hamkorbank-web-view/callback-status":      # sayt to'lovni bankdan faqat shunda so'raydi
            if not self._signed(request):
                return ok({"error": "auth"}, 401)
            if body["id"] not in self.paid_at_bank:
                return ok({"data": "CREATED"})
            asyncio.get_running_loop().call_later(2, self.orders[self.chosen[body["id"]]].update, {"state": "ORDER_COMPLETED_SUCCESSFULLY"})
            return ok({"data": "PAID"})
        if path == "/api/v3/query/orders/list":
            if not self._signed(request):
                return ok({"error": "auth"}, 401)
            if self.broken:
                return ok({"error": "server"}, 500)
            rows = [{"orderId": f"UO9{n}", "finalStatus": "ORDER_COMPLETED_SUCCESSFULLY"} for n in range(self.older)]
            rows += [{"orderId": k, "finalStatus": v["state"]} for k, v in reversed(self.orders.items()) if v.get("state")]
            return ok({"totalElements": len(rows), "data": rows[:body["length"]]})
        if m := re.fullmatch(r"/api/v1/document/(\w+)/pdf", path):
            return ok(base64.b64encode(b"%PDF-1.4 " + m[1].encode()).decode())
        return ok({"data": None, "errors": None})


class Telegram:
    """Bot API o'rnida: botning xabarlarini yig'adi va foydalanuvchi nomidan yozish, bosish imkonini beradi."""

    def __init__(self):
        self.chats: dict[int, dict[int, dict]] = {}     # suhbat -> {xabar raqami: xabar}
        self.updates: asyncio.Queue = asyncio.Queue()
        self.calls: list[tuple[str, dict]] = []
        self.files: dict[str, bytes] = {}
        self.pinned: dict[int, int] = {}
        self.blocked: set[int] = set()
        self.slow = 0.0                                 # Telegram har bir xabarni shuncha soniyada qabul qilyapti
        self.n, self.u = 100, 0

    def app(self) -> web.Application:
        app = web.Application(client_max_size=50_000_000)
        app.router.add_route("*", "/bot{token}/{method}", self.handle)
        app.router.add_get("/file/bot{token}/{path:.*}", self.download)
        return app

    async def download(self, request):
        return web.Response(body=self.files[request.match_info["path"]])

    def _message(self, chat: int, **extra) -> dict:
        self.n += 1
        m = {"message_id": self.n, "date": 1798170000, "chat": {"id": chat, "type": "private", "first_name": "X"}, **extra}
        self.chats.setdefault(chat, {})[self.n] = m
        return m

    async def handle(self, request: web.Request) -> web.Response:
        method = request.match_info["method"]
        form, d = await request.post() if request.can_read_body else {}, {}
        for k, v in form.items():
            if hasattr(v, "file"):
                d[k] = {"name": v.filename, "body": v.file.read()}
                self.files[v.filename] = d[k]["body"]
                self.files[k] = d[k]["body"]
            else:
                try:
                    d[k] = json.loads(v)
                except (ValueError, TypeError):
                    d[k] = v
        reply = lambda x: web.json_response({"ok": True, "result": x})
        bad = lambda code, text: web.json_response({"ok": False, "error_code": code, "description": text}, status=code)
        if method != "getUpdates":
            self.calls.append((method, d))
        chat = int(d.get("chat_id") or 0)
        if chat in self.blocked and method.startswith(("send", "copy")):
            return bad(403, "Forbidden: bot was blocked by the user")
        if method == "getMe":
            flags = ("can_join_groups", "can_read_all_group_messages", "supports_guest_queries", "supports_inline_queries", "needs_inline_query_location",
                     "can_connect_to_business", "has_main_web_app", "has_topics_enabled", "allows_users_to_create_topics", "has_topic_sidebar",
                     "can_manage_bots", "supports_join_request_queries")
            return reply({"id": 1, "is_bot": True, "first_name": "Bot", "username": "sinov_bot"} | dict.fromkeys(flags, False))
        if method == "getUpdates":
            out = []
            try:
                out.append(await asyncio.wait_for(self.updates.get(), min(float(d.get("timeout") or 0), 0.5)))
                while not self.updates.empty():
                    out.append(self.updates.get_nowait())
            except asyncio.TimeoutError:
                pass
            return reply(out)
        if method == "getChat":
            m = self.chats.get(chat, {}).get(self.pinned.get(chat, 0))
            return reply({"id": chat, "type": "private", "accent_color_id": 0, "max_reaction_count": 1, "accepted_gift_types": {
                "unlimited_gifts": True, "limited_gifts": True, "unique_gifts": True, "premium_subscription": True, "gifts_from_channels": True}, **({"pinned_message": m} if m else {})})
        if method == "pinChatMessage":
            self.pinned[chat] = int(d["message_id"])
            return reply(True)
        if method == "getFile":
            return reply({"file_id": d["file_id"], "file_unique_id": "u", "file_path": d["file_id"]})
        if method in ("sendMessage", "sendPhoto", "sendDocument", "copyMessage"):
            if self.slow:
                await asyncio.sleep(self.slow)
            extra = {"text": d["text"]} if method == "sendMessage" else {}
            if method == "sendDocument":
                name = d["document"].split("://")[-1] if isinstance(d["document"], str) else d["document"]["name"]
                real = next((x["name"] for x in d.values() if isinstance(x, dict) and "body" in x), name)
                extra = {"document": {"file_id": real, "file_unique_id": "u", "file_name": real}, "caption": d.get("caption", "")}
            if method == "sendPhoto":
                extra = {"photo": [{"file_id": d["photo"], "file_unique_id": "u", "width": 1, "height": 1}], "caption": d.get("caption", "")}
            if method == "copyMessage":
                source = self.chats[int(d["from_chat_id"])][int(d["message_id"])]
                extra = {k: source[k] for k in ("text", "photo", "document", "caption") if k in source}
                if "caption" in d and "text" not in source:
                    extra["caption"] = d["caption"]
            if reply_to := (d.get("reply_parameters") or {}).get("message_id") or d.get("reply_to_message_id"):
                extra["reply_to_message"] = {k: v for k, v in self.chats[chat][int(reply_to)].items() if k[0] != "_"}
            m = self._message(chat, **{"from": {"id": 1, "is_bot": True, "first_name": "Bot"}}, **extra, _kb=d.get("reply_markup"), _silent=bool(d.get("disable_notification")))
            return reply({"message_id": m["message_id"]} if method == "copyMessage" else {k: v for k, v in m.items() if k[0] != "_"})
        if method in ("editMessageText", "editMessageReplyMarkup", "editMessageCaption", "editMessageMedia"):
            m = self.chats.get(chat, {}).get(int(d["message_id"]))
            if not m:
                return bad(400, "Bad Request: message to edit not found")
            if method == "editMessageText" and "text" not in m:
                return bad(400, "Bad Request: there is no text in the message to edit")
            new = dict(m)
            if method == "editMessageText":
                new["text"] = d["text"]
            if "caption" in d:
                new["caption"] = d["caption"]
            new["_kb"] = d.get("reply_markup")
            if method != "editMessageMedia" and new == m:
                return bad(400, "Bad Request: message is not modified")
            m.update(new)
            return reply({k: v for k, v in m.items() if k[0] != "_"})
        if method == "deleteMessage":
            self.chats.get(chat, {}).pop(int(d["message_id"]), None)
            return reply(True)
        return reply(True)

    # --- foydalanuvchi nomidan
    def _from(self, uid: int) -> dict:
        return {"id": uid, "is_bot": False, "first_name": f"Odam{uid}", "username": f"odam{uid}", "language_code": "uz"}

    async def _push(self, **update) -> None:
        self.u += 1
        await self.updates.put({"update_id": self.u, **update})

    async def say(self, uid: int, text: str = "", **extra) -> int:
        if text:
            extra["text"] = text
        m = self._message(uid, **{"from": self._from(uid)}, **extra)
        await self._push(message=m)
        return m["message_id"]

    async def press(self, uid: int, label: str) -> None:
        """Suhbatdagi oxirgi shunday yozuvli tugmani bosadi."""
        for mid in sorted(self.chats[uid], reverse=True):
            for row in ((self.chats[uid][mid].get("_kb") or {}).get("inline_keyboard") or []):
                for b in row:
                    if label in b["text"] and "callback_data" in b:
                        m = {k: v for k, v in self.chats[uid][mid].items() if k[0] != "_"}
                        m["reply_markup"] = self.chats[uid][mid]["_kb"]          # haqiqiy Telegramdagidek: xabar tugmalari bilan keladi
                        return await self._push(callback_query={"id": str(self.u), "from": self._from(uid), "chat_instance": "1", "message": m, "data": b["callback_data"]})
        raise AssertionError(f"'{label}' tugmasi yo'q. Bor tugmalar: {self.buttons(uid)}")

    def buttons(self, uid: int) -> list[str]:
        last = self.chats[uid][max(self.chats[uid])]
        return [b["text"] for row in ((last.get("_kb") or {}).get("inline_keyboard") or []) for b in row]

    def texts(self, uid: int, n: int = 3) -> list[str]:
        items = [m for _, m in sorted(self.chats.get(uid, {}).items())]
        return [m.get("text") or m.get("caption") or "[fayl]" for m in items][-n:]

    async def see(self, uid: int, part: str, timeout: float = 15, after: int = 0) -> dict:
        """Shu matnli xabar kelguncha kutadi (`after`: faqat shu raqamdan keyingilari)."""
        end = asyncio.get_running_loop().time() + timeout
        while asyncio.get_running_loop().time() < end:
            for _, m in sorted(self.chats.get(uid, {}).items(), reverse=True):
                if part in (m.get("text") or m.get("caption") or "") and m["message_id"] > after:
                    return m
            await asyncio.sleep(0.05)
        raise AssertionError(f"{uid} ga '{part}' kelmadi. Oxirgilari: {self.texts(uid, 4)}")
