let JWT_TOKEN = localStorage.getItem('brightpath_token') || '';
async function apply(){
  const body={full_name:document.getElementById('name').value,email:document.getElementById('email').value,programme:document.getElementById('programme').value,qualification:document.getElementById('qualification').value,motivation:document.getElementById('motivation').value};
  const r=await fetch('/api/apply',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}); const d=await r.json();
  document.getElementById('applyResult').innerText=r.ok?`✅ ID: ${d.application_id} | ${d.eligibility} - ${d.reason}`:`❌ ${JSON.stringify(d)}`;
}
async function askAI(){
  const r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:document.getElementById('question').value,programme:document.getElementById('programme').value})}); const d=await r.json();
  document.getElementById('aiAnswer').innerText=`🤖 Gemini: ${d.answer}`;
}
async function officerLogin(){
  const r=await fetch('/api/officer/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:document.getElementById('officerEmail').value,password:document.getElementById('officerPass').value})}); const d=await r.json();
  if(r.ok){JWT_TOKEN=d.token; localStorage.setItem('brightpath_token',JWT_TOKEN); document.getElementById('loginResult').innerText=`✅ Logged in as ${d.officer}. Token saved 1 hour.`;} else document.getElementById('loginResult').innerText=`❌ ${d.error}`;
}
async function review(){
  const id=document.getElementById('appId').value;
  const r=await fetch(`/api/review/${id}`,{method:'POST',headers:{'Content-Type':'application/json','Authorization':`Bearer ${JWT_TOKEN}`},body:JSON.stringify({decision:document.getElementById('decision').value,reason:document.getElementById('reason').value})}); const d=await r.json();
  document.getElementById('officerResult').innerText=JSON.stringify(d);
}
async function getSummary(){
  const id=document.getElementById('appId').value; const r=await fetch(`/api/summary/${id}`); const d=await r.json();
  document.getElementById('summaryResult').innerText=`🧠 ${d.ai_model}: ${d.summary}`;
}

