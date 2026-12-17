import{a as h,b as m,c as g}from"./api.QB7utCa9.js";const i=document.querySelector("[data-event-picker]"),r=document.querySelector("[data-totals]"),l=document.querySelector("[data-daily]"),d=document.querySelector("[data-range]"),c=document.querySelector("[data-status]");function u(e){c&&(c.textContent=e,c.hidden=!1)}function o(e,t,n){return`<article class="kpi"><p class="kpi__label">${e}</p><p class="kpi__value">${t}</p><p class="kpi__hint">${n}</p></article>`}function f(e){const{totals:t,conversion:n}=e;r&&(r.innerHTML=`<div class="kpi-grid">
        ${o("Views",String(t.views),"Event detail impressions")}
        ${o("Checkout starts",String(t.checkout_starts),"Checkout opened")}
        ${o("Registrations",String(t.registrations),"Completed")}
        ${o("Revenue",g(t.revenue),"Paid registrations")}
        ${o("View → checkout",`${n.view_to_checkout}%`,"Top of funnel")}
        ${o("Checkout → registration",`${n.checkout_to_registration}%`,"Completion rate")}
      </div>`);const s=e.by_day??[],p=Math.max(1,...s.map(a=>Number(a.views)||0));l&&(l.innerHTML=s.length?`<div class="panel daily">${s.map(a=>`
            <div class="daily__col" title="${a.date}: ${a.views} views, ${a.registrations} registrations">
              <span class="daily__bar" style="height:${Math.max(4,Math.round((Number(a.views)||0)/p*100))}%"></span>
              <span class="daily__label">${String(a.date).slice(5)}</span>
            </div>`).join("")}</div>`:'<div class="empty">No metrics recorded yet. Views and checkouts are counted from the public event pages.</div>'),d&&(d.textContent=s.length?`${s.length} day${s.length===1?"":"s"} of data`:"")}async function v(e){if(e)try{f(await h(e))}catch(t){u(t.message)}}async function y(){try{const e=await m();if(!i)return;i.innerHTML=e.length?e.map(n=>`<option value="${n.slug}">${n.title}</option>`).join(""):'<option value="">No events</option>';const t=new URLSearchParams(window.location.search).get("event");t&&e.some(n=>n.slug===t)&&(i.value=t),i.value?v(i.value):r&&(r.innerHTML='<div class="empty">Create an event first.</div>')}catch(e){u(e.message)}}i?.addEventListener("change",()=>void v(i.value));document.addEventListener("dashboard:session",()=>void y(),{once:!0});
