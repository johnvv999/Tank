cd /home/user/tank/CAD/DeckMount
pandoc ASSEMBLY.md -f gfm -t html5 -s --metadata title="Tank deck mount: assembly guide" -c /tmp/claude-0/pdf/style.css -o /tmp/claude-0/pdf/assembly.html --resource-path=. 
python3 /tmp/claude-0/pdf/jpg.py
node -e '
const {chromium}=require("playwright");(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto("file:///tmp/claude-0/pdf/assembly.html",{waitUntil:"networkidle"});
await p.pdf({path:"/home/user/tank/CAD/DeckMount/ASSEMBLY.pdf",format:"Letter",margin:{top:"14mm",bottom:"14mm",left:"12mm",right:"12mm"},printBackground:true,displayHeaderFooter:true,headerTemplate:"<span></span>",footerTemplate:"<div style=\"font-size:8px;width:100%;text-align:center;\">Tank deck mount assembly guide · page <span class=pageNumber></span> of <span class=totalPages></span></div>"});
await b.close();})();'
