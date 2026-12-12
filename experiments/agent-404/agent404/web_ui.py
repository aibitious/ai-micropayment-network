"""Product-facing, privacy-preserving pages for the free Agent404 experiment."""
from __future__ import annotations

from html import escape
import json
from .lab import TOOLS, LIMITATIONS
from . import wave2

EXAMPLES = {
    "json_guard": {"document": {"id": 3}, "schema": {"type": "object", "required": ["id"], "properties": {"id": {"type": "integer"}}}},
    "csv_doctor": {"csv_text": "id,name\n1,Ana\n1,\n2,Bo\n", "key_columns": ["id"]},
    "invoice_audit": {"currency": "PLN", "lines": [{"quantity": "2", "unit_price": "10.00", "tax_rate": "23"}], "declared_gross": "24.60"},
    "secret_shield": {"text": "Example text without real credentials"},
    "openapi_preflight": {"spec": {"openapi": "3.1.0", "info": {"title": "Sample API", "version": "1.0"}, "paths": {}}},
    "mcp_preflight": {"server": {"name": "io.github.example/sample", "version": "0.1.0", "description": "Synthetic MCP server", "remotes": [{"type": "streamable-http", "url": "https://example.org/mcp"}]}},
    "header_audit": {"headers": {"content-type": "text/html", "x-content-type-options": "nosniff"}},
    "robots_check": {"robots_txt": "User-agent: *\nDisallow: /private\n", "paths": ["/", "/products", "/private/data"]},
    "schema_diff": {"before": {"id": 1, "name": "Example"}, "after": {"id": "1", "label": "Example"}},
}

STYLE = """
:root{color-scheme:dark;--bg:#0b1220;--card:#141f30;--text:#edf3fc;--muted:#9cadc3;--accent:#7cc7ff;--line:#30445d}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 system-ui,-apple-system,Segoe UI,sans-serif}
a{color:var(--accent)}a:hover{text-decoration:underline}a:focus-visible,button:focus-visible,textarea:focus-visible{outline:3px solid #f8d46c;outline-offset:3px}
header{border-bottom:1px solid var(--line);background:#101b2c}header nav{max-width:1120px;margin:auto;display:flex;flex-wrap:wrap;gap:1.2rem;align-items:center;padding:1rem 1.3rem}
.brand{font-weight:800;color:var(--text);text-decoration:none;letter-spacing:.04em;margin-right:auto}
main{max-width:1120px;margin:auto;padding:2.5rem 1.3rem 4rem}h1{font-size:clamp(2rem,5vw,3.6rem);letter-spacing:-.035em;line-height:1.1;max-width:880px}h2{font-size:1.5rem;line-height:1.25;margin-top:2.4rem}
.lead{font-size:1.14rem;color:#c6d4e5;max-width:760px}.muted,small{color:var(--muted)}.pill{display:inline-block;border:1px solid #345e73;padding:.25rem .7rem;border-radius:50px;color:#b3e4f9;font-size:.82rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:1rem}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1.3rem}
.card h3{margin-top:0}.card p{color:#b9c7d8}.button,button{display:inline-block;background:#9bd8ff;color:#092037;border:0;border-radius:8px;padding:.7rem 1.1rem;font:inherit;font-weight:750;cursor:pointer;text-decoration:none}
.button:hover,button:hover{background:#c8eaff;text-decoration:none}.secondary{background:transparent;color:var(--accent);border:1px solid #4d7795}
.actions{display:flex;flex-wrap:wrap;gap:.8rem;margin:1.6rem 0}
pre,textarea,code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}pre{background:#07101c;color:#d0e3ef;padding:1rem;border:1px solid var(--line);border-radius:8px;white-space:pre-wrap;overflow-wrap:anywhere}
textarea{width:100%;min-height:210px;border:1px solid #54708b;background:#081626;color:#eaf3fc;border-radius:8px;padding:1rem;font-size:.93rem}
footer{border-top:1px solid var(--line);padding:1.4rem;text-align:center;color:var(--muted)}
.notice{border-left:3px solid #f8d46c;padding:.8rem 1rem;background:#1d2734;color:#dce7f5}
"""

def _page(title: str, description: str, canonical: str, body: str) -> str:
    doc = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="@DESC@">
<meta property="og:title" content="@TITLE@"><meta property="og:description" content="@DESC@">
<link rel="canonical" href="@CANON@"><title>@TITLE@</title><style>@STYLE@</style>
</head><body><header><nav><a class="brand" href="/404/">AIBITIOUS / 404 LAB</a>
<a href="/404/tools/">Tools</a><a href="/404/docs">API reference</a>
<a href="/404/llms.txt">For AI agents</a><a href="https://github.com/aibitious/ai-micropayment-network/tree/main/experiments/agent-404">Source</a></nav></header>
<main>@BODY@</main><footer>Experimental tools · Free to test · No payments · No production data or secrets</footer></body></html>"""
    for key, val in (("@TITLE@", escape(title, quote=True)), ("@DESC@", escape(description, quote=True)),
                     ("@CANON@", escape(canonical, quote=True)), ("@STYLE@", STYLE), ("@BODY@", body)):
        doc = doc.replace(key, val)
    return doc

def landing() -> str:
    body = """<span class="pill">Public experiment · 32 free tools</span>
<h1>Catch data and integration errors before they reach production.</h1>
<p class="lead">Small, deterministic checks for developers and AI agents. Inspect JSON, CSV, invoices, API contracts, MCP metadata and schema drift. Use REST or a public Streamable HTTP MCP server.</p>
<div class="actions"><a class="button" href="/404/tools/?src=landing">Try a working demo</a>
<a class="button secondary" href="/404/v1/lab/catalog?src=landing">Machine-readable catalog</a></div>
<section class="grid">
<article class="card"><h3>Broken input?</h3><p>Spot missing JSON fields, inconsistent CSV rows and unexpected schema changes before an agent acts on them.</p><a href="/404/tools/json_guard?src=landing">Run JSON Guard</a></article>
<article class="card"><h3>Uncertain API integration?</h3><p>Inspect supplied OpenAPI metadata and MCP registration documents without executing third-party code.</p><a href="/404/tools/openapi_preflight?src=landing">Check an API contract</a></article>
<article class="card"><h3>Wrong calculated totals?</h3><p>Recalculate sample invoice line totals with decimal arithmetic; no claim of legal or tax certification.</p><a href="/404/tools/invoice_audit?src=landing">Try invoice arithmetic</a></article></section>
<h2>22 more agent decision tools — second wave</h2>
<p>Beyond the original ten validators, explore 22 free simulations for action approval, workflow recovery, evidence provenance, budgets, idempotency, release gates and reliability. They have their own test window and usage metrics.</p>
<div class="actions"><a class="button" href="/404/wave2/?src=landing">Explore 22 new prototypes</a>
<a class="button secondary" href="/404/v1/wave2/catalog?src=landing">Second-wave API catalog</a></div>
<h2>Check up to 100 paths in one call</h2>
<p>Compare robots.txt before a release. Spot blocked pages and the exact rule that changed access.</p>
<a class="button" href="/404/tools/robots_check?src=landing">Compare robots.txt</a>
<h2>Connect from your agent</h2>
<p><a href="/404/v1/examples">Copy exact MCP arguments for all 32 tools</a></p>
<p>Use <a href="/404/mcp/">MCP Streamable HTTP</a> or standard <a href="/404/openapi.json">OpenAPI</a>. Explore the <a href="/404/v1/lab/catalog">tool catalog</a> for exact input schemas.</p>
<pre>https://aibitious.com/404/mcp/</pre>
<h2>What would help next?</h2>
<p>Click to share one anonymous request for a feature. Only the selected topic is submitted.</p>
<div class="actions"><button data-topic="Robots rules change alerts">Robots change alerts</button>
<button data-topic="Robots batch CI integration">CI integration</button>
<button data-topic="CSV claim credit reconciliation">Match claims to credits</button></div>
<p role="status" id="feedback"></p>
<script>
document.querySelectorAll('[data-topic]').forEach(b=>b.onclick=async()=>{
 b.disabled=true;
 try {
 const r=await fetch('/404/v1/gaps',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({topic:b.dataset.topic,consent_to_aggregate:true})});
 if(!r.ok || (await r.json()).status!=='recorded') throw Error();
 document.querySelector('#feedback').textContent='Request recorded. Thank you.';
 }catch{b.disabled=false;document.querySelector('#feedback').textContent='Could not save your request.';}
});
</script>
<h2>Transparent by design</h2>
<p>We count tool outcomes and estimate returning networks with pseudonymous identifiers for 30 days. Networks can represent multiple people or agents.</p>
<p>All nine validators work on supplied data in memory. Only CVE Verify queries the official NIST NVD database. The public experiment has usage limits and no billing. The tools are advisory and cannot certify security, regulatory compliance or factual truth.</p>
<p class="notice">Use synthetic or public examples. Never submit credentials, personal information, private invoices or production records. The demo does not need registration.</p>
<p><a href="/404/tools/">See all ten experiments</a> · <a href="/404/health">Service status</a> · <a href="/404/llms.txt">Agent discovery reference</a></p>"""
    return _page("AIBITIOUS 404 LAB — 32 Free REST and MCP Tools",
                 "Try 32 free tools: 10 data and API checks plus 22 agent decision simulations. REST and MCP, synthetic demos, no account or payments.",
                 "https://aibitious.com/404/", body)

def directory() -> str:
    cards = ''.join('<article class="card"><h3><a href="/404/tools/'+escape(slug)+'?src=directory">'+escape(title)+'</a></h3><p>'+escape(desc)+'</p><a href="/404/tools/'+escape(slug)+'?src=directory">Try with synthetic data</a></article>' for slug,(title,desc) in TOOLS.items())
    body = ('<span class="pill">9 offline validators + CVE evidence</span>'
            '<h1>Choose the error you need to catch.</h1>'
            '<p class="lead">Every validator has a prefilled safe example, a live result preview, and a matching REST/MCP interface.</p>'
            '<section class="grid">'+cards+'</section>'
            '<h2>10. CVE Verify</h2><p>Retrieve public vulnerability records from NIST NVD. '
            'This is an older baseline, separate from the nine new offline validators. '
            '<a href="/404/tools/cve_verify?src=directory">Explore CVE Verify</a>.</p>'
            '<p><a class="button" href="/404/wave2/?src=directory">Also explore 22 decision-support prototypes</a></p><p class="notice">Tests are free, but not certifications or security audits. Only use synthetic or public data.</p>')
    return _page("10 Free AI Agent Tools — AIBITIOUS 404 LAB",
                 "Try JSON validation, CSV quality, invoice math, schema diff and API/MCP contract checks without signing up.",
                 "https://aibitious.com/404/tools/", body)

def robots_compare():
    return r"""<section class="card" id="compare">
<h2 style="margin-top:0">Will this change block your pages?</h2>
<p>Compare two public robots.txt files for one crawler. These examples go to the LAB API when you click Compare. No site is crawled.</p>
<form id="diff-form">
<div class="grid">
<div><label for="before">Before</label><textarea rows="5" style="min-height:8rem" id="before" spellcheck="false" maxlength="14000">User-agent: *
Disallow: /admin/
Disallow: /offers/</textarea></div>
<div><label for="after">After</label><textarea rows="5" style="min-height:8rem" id="after" spellcheck="false" maxlength="14000">User-agent: *
Disallow: /admin/
Disallow: /products/
Allow: /products/public/</textarea></div>
</div>
<div class="grid">
<div><label for="targets">Paths · one per line</label><textarea id="targets" style="min-height:9rem" required maxlength="20000">/
/products/42
/products/public/42
/offers/summer
/admin/settings</textarea></div>
<div><label for="crawler">Crawler</label><input id="crawler" maxlength="120" required value="Googlebot" style="display:block;width:100%;padding:.75rem;font:inherit;border-radius:8px">
<p class="muted">Use a product token or * for general rules. The two files and path list share a 20 KB limit.</p></div>
</div>
<div class="actions"><button type="submit">Compare access</button>
<a href="https://github.com/aibitious/ai-micropayment-network/tree/main/experiments/agent-404#robots-check-in-github-actions">Run offline in GitHub Actions ↗</a></div>
</form>
<div id="diff-result" aria-live="polite"></div></section>
<script>
(() => {
  const byId = id => document.getElementById(id);
  const form = byId('diff-form'), out = byId('diff-result');
  let revision = 0;
  form.addEventListener('input', () => {revision++; out.replaceChildren()});
  form.addEventListener('submit',async e => {
    e.preventDefault();
    const id = ++revision;
    const body = JSON.stringify({previous_robots_txt:byId('before').value,robots_txt:byId('after').value,
      agent:byId('crawler').value.trim(),paths:byId('targets').value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean)});
    out.textContent='Comparing…';
    const button = form.querySelector('button');
    button.disabled=true;
    try {
      const res = await fetch('/404/v1/lab/robots_check',{method:'POST',
        headers:{'Content-Type':'application/json','X-404-Client-Surface':'web-playground'},body});
      const data = await res.json();
      if(id !== revision) return;
      if(!res.ok){out.textContent=String(data.detail || 'Check the input and try again.');return}
      const d=data.details;
      const title=document.createElement('h3');
      title.textContent=d.newly_blocked+' newly blocked · '+d.newly_allowed+' reopened · '+d.checked+' checked';
      out.replaceChildren(title);
      for(const row of d.results){
        const line=document.createElement('div'), label=document.createElement('strong');
        line.style.cssText='padding:.7rem 0;border-top:1px solid #345e73;overflow-wrap:anywhere';
        label.style.color=({blocked:'#ffac92',opened:'#92e7c7'})[row.change]||'#b7c8da';
        label.textContent=({blocked:'Newly blocked',opened:'Reopened'})[row.change]||(row.allowed?'Still allowed':'Still blocked');
        line.append(label,document.createTextNode('  '+row.path));
        const reason=document.createElement('small');
        reason.textContent='Before · '+row.previous_rule+' → After · '+row.rule+(row.line?' (line '+row.line+')':'');
        line.append(document.createElement('br'),reason);out.append(line);
      }
    } catch {if(id===revision)out.textContent='Could not compare the files. Try again.'}
    finally {button.disabled=false}
  });
})();
</script>"""


def tool_detail(slug: str) -> str:
    title, desc = TOOLS[slug]
    sample = json.dumps(EXAMPLES[slug], indent=2, ensure_ascii=False)
    body = ('<span class="pill">Free live demo · Synthetic input</span>'
            '<h1>'+escape(title)+'</h1><p class="lead">'+escape(desc)+'</p>'
            '<p class="notice">'+escape(LIMITATIONS[slug])+
            ' Do not paste private records, credentials or production data.</p>'
            + (robots_compare() if slug == 'robots_check' else '') +
            '<h2>Try it now</h2><p>The example is synthetic. Edit it if needed. '
            'The request is sent to the same public API used by agents.</p>'
            '<form id="demo" data-slug="'+escape(slug,quote=True)+'"><label for="payload">JSON request body</label>'
            '<textarea id="payload" maxlength="20000" spellcheck="false">'+escape(sample)+'</textarea>'
            '<div class="actions"><button type="submit">Run free check</button></div></form>'
            '<h2>Result</h2><pre id="output" aria-live="polite">Run the synthetic example to see the response.</pre>'
            '<h2>Connect via REST or MCP</h2><pre>POST https://aibitious.com/404/v1/lab/'+escape(slug)+'</pre>'
            '<p>MCP endpoint: <a href="/404/mcp/">/404/mcp/</a>. '
            '<a href="/404/v1/lab/catalog">Exact catalog</a> · '
            '<a href="/404/docs">OpenAPI reference</a> · '
            '<a href="/404/tools/">All tools</a></p>')
    body += """<script>
const form = document.getElementById('demo');
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const output=document.getElementById('output');
  output.textContent='Running...';
  try {
    const endpoint=new URL('../v1/lab/'+encodeURIComponent(form.dataset.slug),location.href);
    const response=await fetch(endpoint,{method:'POST',headers:{
      'Content-Type':'application/json','X-404-Client-Surface':'web-playground'
    },body:document.getElementById('payload').value});
    const text=await response.text();
    try {output.textContent=JSON.stringify(JSON.parse(text),null,2);} catch {output.textContent=text.slice(0,3000);}
    if(!response.ok) output.textContent='HTTP '+response.status+'\\n'+output.textContent;
  } catch {
    output.textContent='Network error. Check availability and retry.';
  }
});
</script>"""
    return _page(title + " — Free Live Demo | AIBITIOUS 404",
                 desc + " Try a synthetic example with REST or MCP. No account or payments required.",
                 "https://aibitious.com/404/tools/"+slug, body)


def cve_detail() -> str:
    body = ('<span class="pill">Original LAB tool · official source lookup</span>'
            '<h1>CVE Verify</h1>'
            '<p class="lead">Look up one public CVE identifier in the NIST National Vulnerability Database. '
            'The response links to its source record and reports when that record was fetched.</p>'
            '<p class="notice">This is a record lookup, not a vulnerability scan or proof of exploitation. '
            'It contacts NVD, so a daily upstream quota and cache apply. Submit only public CVE IDs.</p>'
            '<h2>Use REST</h2><pre>POST https://aibitious.com/404/v1/resolve\n'
            'Content-Type: application/json\n\n{"identifier":"CVE-2024-3094"}</pre>'
            '<p><a href="/404/docs">OpenAPI reference</a> · '
            '<a href="/404/mcp/">MCP endpoint</a> · '
            '<a href="/404/tools/">Original tools</a> · '
            '<a href="/404/wave2/">22 decision prototypes</a></p>')
    return _page('CVE Verify — NVD Record Lookup | AIBITIOUS 404',
                 'Look up one public CVE identifier against official NIST NVD records through REST or MCP. Free, rate limited, and advisory.',
                 'https://aibitious.com/404/tools/cve_verify', body)


def wave2_directory() -> str:
    cards = ''.join(
        '<article class="card"><h3><a href="/404/wave2/'+escape(slug)+'?src=directory">'+
        escape(title)+'</a></h3><p>'+escape(desc)+'</p>'+
        '<a href="/404/wave2/'+escape(slug)+'?src=directory">Try synthetic example</a></article>'
        for slug, (title, desc) in wave2.TOOLS.items())
    body = ('<span class="pill">Second cohort · 22 decision-support prototypes</span>'
            '<h1>Simulate the decisions your agent makes before it acts.</h1>'
            '<p class="lead">Offline, limited, deterministic checks for agent permissions, '
            'budget envelopes, workflow recovery, source provenance and other pre-action decisions. '
            'These are advisory simulations, not production enforcement.</p>'
            '<section class="grid">'+cards+'</section>'
            '<p class="notice">Only use synthetic or public data. No credential collection, '
            'payments, live workflow execution or compliance certification.</p>'
            '<p><a href="/404/tools/">Original 10 LAB tools</a> · '
            '<a href="/404/v1/wave2/catalog">22-machine catalog with examples</a></p>')
    return _page("22 Agent Decision Prototypes — AIBITIOUS 404 LAB",
                 "Try 22 free offline AI-agent decision simulations with synthetic inputs. REST and MCP interfaces; no payments.",
                 "https://aibitious.com/404/wave2/", body)


def wave2_detail(slug: str) -> str:
    title, description = wave2.TOOLS[slug]
    sample = json.dumps(wave2.EXAMPLES[slug], indent=2, ensure_ascii=False)
    body = (
        '<span class="pill">Second-wave prototype · free</span>'
        '<h1>'+escape(title)+'</h1><p class="lead">'+escape(description)+'</p>'
        '<p class="notice">'+escape(wave2.LIMITATIONS[slug])+
        ' Try only synthetic or non-sensitive data; this check never executes actions.</p>'
        '<h2>Try the synthetic example</h2>'
        '<form id="wave2-demo" data-slug="'+escape(slug, quote=True)+'">'
        '<label for="payload">Request JSON</label>'
        '<textarea id="payload" maxlength="20000" spellcheck="false">'+escape(sample)+'</textarea>'
        '<div class="actions"><button type="submit">Run simulation</button></div></form>'
        '<h2>Result</h2><pre id="output" aria-live="polite">Run the example to view findings.</pre>'
        '<h2>Connect your agent</h2><pre>POST https://aibitious.com/404/v1/wave2/'+escape(slug)+'</pre>'
        '<p><a href="/404/v1/wave2/catalog">Machine-readable examples</a> · '
        '<a href="/404/mcp/">MCP endpoint</a></p>'
        '<h2>Would you be interested in a more advanced version?</h2>'
        '<p class="muted">Optional anonymous research signal. Not a purchase or payment commitment.</p>'
        '<div class="actions"><button type="button" class="secondary" data-signal="pricing">See future pricing</button>'
        '<button type="button" class="secondary" data-signal="pilot">Consider a future pilot</button></div>'
        '<p id="signal-result" role="status" aria-live="polite"></p>'
        '<p><a href="/404/wave2/">Explore all 22 prototypes</a> · '
        '<a href="/404/tools/">Original ten LAB tools</a></p>'
    )
    body += """<script>
const form = document.getElementById('wave2-demo');
const slug = form.dataset.slug;
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const output = document.getElementById('output');
  output.textContent = 'Running...';
  try {
    const response = await fetch('/404/v1/wave2/' + encodeURIComponent(slug), {
      method:'POST', headers:{'Content-Type':'application/json',
                             'X-404-Client-Surface':'web-playground'},
      body: document.getElementById('payload').value
    });
    let text = await response.text();
    try { text = JSON.stringify(JSON.parse(text), null, 2); } catch { text = text.slice(0,3000); }
    output.textContent = (response.ok ? '' : 'HTTP ' + response.status + '\\n') + text;
  } catch {
    output.textContent = 'Network error. Check availability and retry.';
  }
});
document.querySelectorAll('[data-signal]').forEach(button =>
  button.addEventListener('click', async () => {
    const status = document.getElementById('signal-result');
    try {
      const response = await fetch('/404/v1/wave2/' + encodeURIComponent(slug) + '/interest', {
        method:'POST', headers:{'Content-Type':'application/json',
                               'X-404-Client-Surface':'web-playground'},
        body:JSON.stringify({signal:button.dataset.signal})
      });
      status.textContent = response.ok ?
        'Thank you. Anonymous research signal saved; no payment or contact recorded.' :
        'Could not record the research signal.';
    } catch { status.textContent = 'Network error. No signal recorded.'; }
  }));
</script>"""
    return _page(title + " — Interactive Agent Prototype | AIBITIOUS 404",
                 description + " Try a free synthetic demonstration; no paid service or verification implied.",
                 "https://aibitious.com/404/wave2/" + slug, body)
