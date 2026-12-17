import{d as c,c as u}from"./api.QB7utCa9.js";const a=document.querySelector("[data-rows]"),i=document.querySelector("[data-count]"),d=document.querySelector("[data-search]"),n=document.querySelector("[data-status]");let s=[];function r(e){if(a){if(i&&(i.textContent=`${e.length} course${e.length===1?"":"s"}`),!e.length){a.innerHTML='<div class="empty">No courses match this filter.</div>';return}a.innerHTML=`<div class="panel"><table class="table">
      <thead><tr><th>Course</th><th>Language</th><th>Level</th><th class="num">Price</th><th class="num">Rating</th><th></th></tr></thead>
      <tbody>${e.map(t=>`
        <tr>
          <td><strong>${t.title}</strong>${t.is_featured?' <span class="chip chip--published">featured</span>':""}<br /><span class="muted">${t.slug}</span></td>
          <td>${t.language??"—"}</td>
          <td>${String(t.difficulty??"—").replace("_"," ")}</td>
          <td class="num">${u(t.price)}</td>
          <td class="num">${t.rating??"—"}</td>
          <td><div class="table__actions"><a class="button button--sm" href="/courses/${t.slug}/" target="_blank" rel="noopener">View</a></div></td>
        </tr>`).join("")}
      </tbody></table></div>`}}function l(){const e=(d?.value||"").trim().toLowerCase();if(!e)return r(s);r(s.filter(t=>[t.title,t.slug,t.language,t.difficulty].filter(Boolean).some(o=>String(o).toLowerCase().includes(e))))}async function h(){try{s=await c(),l()}catch(e){n&&(n.textContent=e.message,n.hidden=!1),a&&(a.innerHTML='<div class="empty">The course API is unavailable.</div>')}}d?.addEventListener("input",l);document.addEventListener("dashboard:session",()=>void h(),{once:!0});
