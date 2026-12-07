(() => {
 const attributionKeys=['utm_source','utm_medium','utm_campaign','utm_term','utm_content'];
 const arrival=new URLSearchParams(location.search);
 let attribution={};
 try{attribution=JSON.parse(sessionStorage.getItem('teleminds-attribution')||'{}');if(!attribution||typeof attribution!=='object'||Array.isArray(attribution))attribution={};
  if(attributionKeys.some(k=>arrival.has(k))){attribution=Object.fromEntries(attributionKeys.map(k=>[k,(arrival.get(k)||'').slice(0,200)]));sessionStorage.setItem('teleminds-attribution',JSON.stringify(attribution));}
 }catch{attribution=Object.fromEntries(attributionKeys.map(k=>[k,(arrival.get(k)||'').slice(0,200)]));}
 const clock = () => document.querySelectorAll('[data-ist]').forEach(el => {el.textContent = new Intl.DateTimeFormat('en-AU',{timeZone:'Asia/Kolkata',hour:'2-digit',minute:'2-digit',hour12:true}).format(new Date()) + ' IST';});
 clock(); setInterval(clock,60000);
 const dialog=document.querySelector('#certificate');
 document.querySelector('[data-open-certificate]')?.addEventListener('click',()=>dialog.showModal());
 document.addEventListener('keydown',e=>{if(e.key==='Escape') document.querySelectorAll('.why-menu[open]').forEach(el=>el.open=false);});
 document.addEventListener('click',e=>document.querySelectorAll('.why-menu[open]').forEach(el=>{if(!el.contains(e.target))el.open=false;}));
 document.querySelectorAll('a[href*="/contact/"]').forEach(a=>{ const url=new URL(a.href); if(!url.searchParams.has('cta'))url.searchParams.set('cta',a.textContent.trim().slice(0,150));a.href=url.pathname+url.search; });
 const form=document.querySelector('#enterprise-enquiry');if(!form)return;
 const params=new URLSearchParams(location.search);
 const modes=['partner','alliance','trust','general'];
 const setMode=value=>{form.querySelector(`input[name="enquiry"][value="${value}"]`).checked=true;form.querySelectorAll('[data-mode]').forEach(el=>{el.hidden=el.dataset.mode!==value;el.disabled=el.hidden;});};
 setMode(modes.includes(params.get('enquiry'))?params.get('enquiry'):'general');
 form.querySelectorAll('[name="enquiry"]').forEach(el=>el.addEventListener('change',()=>setMode(el.value)));
 form.querySelectorAll('[name="services"]').forEach(el=>el.checked=el.value===params.get('service'));
 const status=form.querySelector('[role="status"]');
 form.addEventListener('submit',async e=>{e.preventDefault();if(!form.reportValidity())return;
  const data=Object.fromEntries(new FormData(form));data.services=new FormData(form).getAll('services');data.consent=!!data.consent;
  data.attribution=Object.fromEntries(['utm_source','utm_medium','utm_campaign','utm_term','utm_content','cta'].map(k=>[k,String(params.get(k)||attribution[k]||'').slice(0,200)]));
  const button=form.querySelector('[type="submit"]');button.disabled=true;status.textContent='Sending your enquiry…';
  try{const response=await fetch('/api/enquiry',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const result=await response.json();if(!response.ok)throw new Error(result.error||'Your enquiry could not be sent. Please try again or call an office.');status.textContent=result.message;form.reset();setMode('general');}
  catch(error){status.textContent=error.message;}
  finally{button.disabled=false;window.turnstile?.reset();}
 });
})();
