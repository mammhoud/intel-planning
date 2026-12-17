import{b as p,d as h,j as g}from"./api.QB7utCa9.js";const a=document.querySelector("[data-kpis]"),d=document.querySelector("[data-next-events]"),c=document.querySelector("[data-updated]");function n(t,r,i){return`<article class="kpi">
      <p class="kpi__label">${t}</p>
      <p class="kpi__value">${r}</p>
      <p class="kpi__hint">${i}</p>
    </article>`}function m(t){return`<tr>
      <td><strong>${t.title}</strong><br /><span class="muted">${t.location||"Online"}</span></td>
      <td>${g(t.start_date)}</td>
      <td><span class="chip chip--${t.status}">${t.status.replace("_"," ")}</span></td>
      <td class="num">${t.seats_left??"—"}</td>
      <td><a class="section__link" href="/registrations?event=${encodeURIComponent(t.slug)}">Attendees →</a></td>
    </tr>`}async function f(){try{const[t,r]=await Promise.all([p(),h()]),i=t.filter(e=>e.status==="published").length,l=t.filter(e=>e.status==="pending_review").length,u=t.filter(e=>e.status==="draft").length,o=[...t].filter(e=>e.start_date&&new Date(e.start_date)>=new Date).sort((e,s)=>String(e.start_date).localeCompare(String(s.start_date)));a&&(a.innerHTML=`<div class="kpi-grid">
          ${n("Events",t.length,`${i} published · ${l} in review · ${u} drafts`)}
          ${n("Courses",r.length,"Published catalogue entries")}
          ${n("Registrations",t.reduce((e,s)=>e+Number(s.registrations??0),0),"Across all events")}
          ${n("Revenue",t.reduce((e,s)=>e+Number(s.revenue??0),0).toFixed(2),"Paid registrations")}
        </div>`),d&&(d.innerHTML=o.length?`<div class="panel"><table class="table"><thead><tr><th>Event</th><th>Date</th><th>Status</th><th class="num">Seats</th><th></th></tr></thead><tbody>${o.slice(0,5).map(m).join("")}</tbody></table></div>`:'<div class="empty">No upcoming events yet — create one from the Events page.</div>'),c&&(c.textContent=`Updated ${new Date().toLocaleTimeString()}`)}catch(t){a&&(a.innerHTML=`<div class="alert">${t.message}</div>`)}}document.addEventListener("dashboard:session",()=>void f(),{once:!0});
