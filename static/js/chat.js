(() => {
 const messagesEl=document.getElementById("chat-messages"), input=document.getElementById("message-input");
 const sendBtn=document.getElementById("send-button"), newBtn=document.getElementById("new-chat");
 const errorEl=document.getElementById("chat-error"), listEl=document.getElementById("conversation-list");
 const escalateBtn=document.getElementById("escalate-button"); let currentConversationId=null;
 function csrf(){const m=document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);return m?decodeURIComponent(m[1]):"";}
 function addMessage(role,text){const el=document.createElement("div");el.className=`message ${role}`;el.textContent=text;messagesEl.appendChild(el);messagesEl.scrollTop=messagesEl.scrollHeight;}
 async function post(url,data){const r=await fetch(url,{method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf()},body:JSON.stringify(data)});const d=await r.json();if(!r.ok)throw new Error(d.error||"Request failed.");return d;}
 async function start(){const d=await post(CHAT_URLS.new,{});currentConversationId=d.conversation_id;messagesEl.innerHTML="";addMessage("assistant","New conversation started. Tell me what IT issue you are experiencing.");const b=document.createElement("button");b.className="conversation-link";b.dataset.id=currentConversationId;b.textContent="New conversation";listEl.prepend(b);}

 async function load(id){currentConversationId=id;const r=await fetch(`${CHAT_URLS.historyBase}${id}/history/`);if(!r.ok)throw new Error("Could not load conversation.");const d=await r.json();messagesEl.innerHTML="";d.messages.forEach(m=>addMessage(m.role,m.content));}

 async function send(){const message=input.value.trim();if(!message)return;errorEl.textContent="";sendBtn.disabled=true;sendBtn.textContent="Thinking...";
 try{if(!currentConversationId)await start();addMessage("user",message);input.value="";const d=await post(`${CHAT_URLS.sendBase}${currentConversationId}/messages/`,{message});addMessage("assistant",d.reply);}
 catch(e){errorEl.textContent=e.message;}finally{sendBtn.disabled=false;sendBtn.textContent="Send";input.focus();}}
  
 sendBtn.addEventListener("click",send);input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send();}});
 newBtn.addEventListener("click",async()=>{try{await start();errorEl.textContent="";}catch(e){errorEl.textContent=e.message;}});
 listEl.addEventListener("click",async e=>{const b=e.target.closest("[data-id]");if(!b)return;try{await load(b.dataset.id);errorEl.textContent="";}catch(err){errorEl.textContent=err.message;}});
 
 escalateBtn.addEventListener("click",async()=>{if(!currentConversationId){errorEl.textContent="Start or select a conversation first.";return;}
 const description=prompt("Briefly describe what remains unresolved:");if(description===null)return;
 try{const d=await post(`${CHAT_URLS.escalateBase}${currentConversationId}/escalate/`,{subject:"IT helpdesk escalation",description,priority:"medium"});addMessage("assistant",`${d.message} Ticket number: ${d.ticket_id}`);}catch(e){errorEl.textContent=e.message;}});

 // Automatically load a conversation selected from the dashboard
 if (INITIAL_CONVERSATION_ID !== null) {load(INITIAL_CONVERSATION_ID).catch(error => {errorEl.textContent = error.message;});}

})();
