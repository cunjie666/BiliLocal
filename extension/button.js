const button=document.createElement('button');
button.textContent='AI 帮我整理';
button.style.cssText='position:fixed;right:20px;bottom:96px;background:#11645c;color:white;border:0;border-radius:24px;padding:12px 20px;font:600 15px sans-serif;cursor:pointer;z-index:99999;box-shadow:0 4px 12px #0002';
button.onclick=()=>chrome.runtime.sendMessage({url:location.href});
document.body.append(button);
function toggleButton(){button.hidden=!/^\/video\/BV[\w]{10}/.test(location.pathname)}
toggleButton();
setInterval(toggleButton,1200);
