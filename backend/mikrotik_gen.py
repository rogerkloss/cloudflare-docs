"""Generates self-contained MikroTik hotspot HTML files (offline-safe).

All CSS/JS is inline. No external CDNs, because captive-portal users have NO
internet until they authenticate. Plans/settings/ad are baked in at generation
time so the pages work fully offline. MikroTik $(...) variables are preserved so
the router substitutes them at serve time.
"""
from html import escape


def _color(settings):
    return settings.get("primary_color") or "#002FA7"


def _wa_link(whatsapp, text):
    from urllib.parse import quote
    return f"https://wa.me/{whatsapp}?text={quote(text)}"


def _plan_cards(settings, plans):
    color = _color(settings)
    wa = (settings.get("whatsapp") or "").replace("+", "").replace(" ", "").replace("-", "")
    cards = []
    for p in sorted(plans, key=lambda x: x.get("order", 0)):
        if not p.get("active", True):
            continue
        highlighted = p.get("highlighted")
        feats = "".join(
            f'<li><span class="chk">&#10003;</span>{escape(str(f))}</li>' for f in (p.get("features") or [])
        )
        badge = '<div class="badge">MAIS VENDIDO</div>' if highlighted else ""
        card_cls = "plan hot" if highlighted else "plan"
        wa_text = f"Ola! Tenho interesse no plano {p.get('name','')} da APL TELECOM."
        cards.append(f"""
        <div class="{card_cls}">
          {badge}
          <div class="plan-speed">{escape(str(p.get('speed','')))}</div>
          <div class="plan-name">{escape(str(p.get('name','')))}</div>
          <div class="plan-price"><span class="cur">R$</span>{escape(str(p.get('price','')))}<span class="per">{escape(str(p.get('period','/mês')))}</span></div>
          <ul class="plan-feats">{feats}</ul>
          <a class="wa-btn" href="{_wa_link(wa, wa_text)}" target="_blank" rel="noopener" data-testid="whatsapp-plan-button">
            <span class="wa-ic">&#9993;</span> Contratar no WhatsApp
          </a>
        </div>""")
    return "".join(cards)


def _base_css(color):
    return f"""
    :root{{--brand:{color};--wa:#25D366;--ink:#0F172A;--muted:#64748B;--line:#e2e8f0;}}
    *{{box-sizing:border-box;margin:0;padding:0;}}
    html,body{{font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#f1f5f9;color:var(--ink);-webkit-font-smoothing:antialiased;}}
    .wrap{{max-width:760px;margin:0 auto;padding:20px 16px 56px;}}
    .topbar{{display:flex;align-items:center;gap:12px;padding:14px 0;}}
    .logo{{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:-.5px;font-size:20px;color:var(--brand);}}
    .logo .mark{{width:38px;height:38px;border-radius:10px;background:var(--brand);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:900;font-size:18px;box-shadow:0 6px 16px rgba(0,47,167,.28);}}
    .logo small{{display:block;font-size:10px;font-weight:600;color:var(--muted);letter-spacing:2px;}}
    .hero{{background:var(--brand);color:#fff;border-radius:20px;padding:26px 22px;position:relative;overflow:hidden;box-shadow:0 18px 40px rgba(0,47,167,.28);}}
    .hero:after{{content:"";position:absolute;right:-60px;top:-60px;width:200px;height:200px;border-radius:50%;background:rgba(255,255,255,.10);}}
    .hero:before{{content:"";position:absolute;right:40px;bottom:-70px;width:150px;height:150px;border-radius:50%;background:rgba(255,255,255,.08);}}
    .hero .tag{{display:inline-block;background:rgba(255,255,255,.18);padding:6px 12px;border-radius:999px;font-size:12px;font-weight:700;letter-spacing:1px;margin-bottom:12px;}}
    .hero h1{{font-size:30px;line-height:1.1;font-weight:900;letter-spacing:-1px;}}
    .hero p{{margin-top:10px;opacity:.92;font-size:15px;max-width:460px;}}
    .cta{{display:block;width:100%;border:0;cursor:pointer;margin-top:22px;background:var(--wa);color:#04310f;font-weight:900;font-size:18px;padding:18px;border-radius:16px;box-shadow:0 12px 26px rgba(37,211,102,.4);transition:transform .15s ease, box-shadow .15s ease;text-align:center;}}
    .cta:active{{transform:scale(.98);}}
    .cta.primary{{background:#fff;color:var(--brand);box-shadow:0 12px 26px rgba(0,0,0,.15);}}
    .cta[disabled]{{background:#cbd5e1;color:#64748b;box-shadow:none;cursor:not-allowed;}}
    .section-title{{margin:34px 4px 14px;font-size:20px;font-weight:800;letter-spacing:-.4px;display:flex;align-items:center;gap:8px;}}
    .section-title small{{font-weight:600;color:var(--muted);font-size:13px;letter-spacing:0;}}
    .plans{{display:grid;grid-template-columns:1fr;gap:14px;}}
    .plan{{background:#fff;border:1px solid var(--line);border-radius:18px;padding:20px;position:relative;box-shadow:0 4px 14px rgba(15,23,42,.05);}}
    .plan.hot{{border:2px solid var(--brand);box-shadow:0 12px 30px rgba(0,47,167,.16);}}
    .badge{{position:absolute;top:-11px;left:20px;background:#F59E0B;color:#3a2500;font-size:11px;font-weight:900;letter-spacing:1px;padding:5px 12px;border-radius:999px;}}
    .plan-speed{{font-size:34px;font-weight:900;letter-spacing:-1px;color:var(--brand);}}
    .plan-name{{font-size:13px;font-weight:700;color:var(--muted);letter-spacing:1px;text-transform:uppercase;margin-top:2px;}}
    .plan-price{{margin:12px 0 4px;font-size:32px;font-weight:900;letter-spacing:-1px;}}
    .plan-price .cur{{font-size:16px;vertical-align:super;margin-right:3px;color:var(--muted);}}
    .plan-price .per{{font-size:14px;font-weight:600;color:var(--muted);margin-left:4px;}}
    .plan-feats{{list-style:none;margin:14px 0 18px;display:grid;gap:9px;}}
    .plan-feats li{{display:flex;align-items:center;gap:9px;font-size:14px;color:#334155;}}
    .chk{{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:50%;background:rgba(37,211,102,.15);color:#0f9d43;font-size:12px;font-weight:900;flex:0 0 auto;}}
    .wa-btn{{display:flex;align-items:center;justify-content:center;gap:8px;text-decoration:none;background:var(--wa);color:#04310f;font-weight:800;padding:14px;border-radius:12px;font-size:15px;}}
    .wa-ic{{font-size:16px;}}
    .foot{{text-align:center;color:var(--muted);font-size:12px;margin-top:34px;line-height:1.7;}}
    .err{{background:#fee2e2;border:1px solid #fecaca;color:#b91c1c;padding:12px 14px;border-radius:12px;font-size:14px;font-weight:600;margin-top:16px;}}
    /* AD screen */
    .adwrap{{display:none;position:fixed;inset:0;background:#0b1220;z-index:50;overflow:auto;}}
    .adwrap.show{{display:block;}}
    .adinner{{max-width:640px;margin:0 auto;min-height:100%;display:flex;flex-direction:column;justify-content:center;padding:24px 18px;}}
    .adcard{{background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.5);}}
    .adbanner{{background:linear-gradient(135deg,var(--brand),#0a1a6b);color:#fff;padding:30px 24px;text-align:center;}}
    .adbanner .k{{font-size:12px;font-weight:800;letter-spacing:3px;opacity:.8;}}
    .adbanner h2{{font-size:28px;font-weight:900;letter-spacing:-.6px;margin:8px 0;}}
    .adbanner p{{opacity:.9;font-size:15px;}}
    .adimg{{width:100%;display:block;max-height:230px;object-fit:cover;background:#0a1a6b;}}
    .adbody{{padding:22px;}}
    .ring{{width:86px;height:86px;margin:4px auto 10px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;color:var(--brand);border:6px solid var(--line);border-top-color:var(--brand);animation:spin 1s linear infinite;}}
    .ring.done{{animation:none;border-color:var(--wa);color:#0f9d43;}}
    @keyframes spin{{to{{transform:rotate(360deg);}}}}
    .adnote{{text-align:center;color:var(--muted);font-size:14px;margin-bottom:16px;}}
    """


def build_login(settings, plans, ad, preview=False):
    color = _color(settings)
    company = settings.get("company_name") or "APL TELECOM"
    minutes = settings.get("free_minutes", 15)
    countdown = int(ad.get("countdown_seconds", 15)) if ad else 15
    ad_title = (ad or {}).get("title") or "Internet de verdade pra sua casa"
    ad_sub = (ad or {}).get("subtitle") or "Fibra ótica de alta velocidade com a APL TELECOM."
    ad_img = (ad or {}).get("image_url") or ""
    ad_enabled = (ad or {}).get("enabled", True)
    plan_cards = _plan_cards(settings, plans)

    # MikroTik variables (preview mode uses dummy values)
    if preview:
        v_link_login = "#"
        v_link_orig = "http://example.com"
        v_mac = "00:11:22:33:44:55"
        v_trial = "yes"
        err_block = ""
    else:
        v_link_login = "$(link-login-only)"
        v_link_orig = "$(link-orig-esc)"
        v_mac = "$(mac-esc)"
        v_trial = "$(trial)"
        err_block = "$(if error)<div class=\"err\" data-testid=\"login-error\">&#9888; $(error)</div>$(endif)"

    ad_img_tag = f'<img class="adimg" src="{escape(ad_img)}" alt="" onerror="this.style.display=\'none\'">' if ad_img else ""
    api_base = settings.get("api_base") or ""

    return f"""<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>{escape(company)} &middot; Wi-Fi Grátis</title>
<style>{_base_css(color)}</style>
</head>
<body>
<div class="wrap" id="home">
  <div class="topbar">
    <div class="logo"><span class="mark">A</span><span>{escape(company)}<small>PROVEDOR DE INTERNET</small></span></div>
  </div>

  <div class="hero">
    <span class="tag">&#128246; WI-FI GRATUITO</span>
    <h1>Ganhe {minutes} minutos<br>de internet grátis</h1>
    <p>Conecte-se agora, sem cadastro. Assista a um anúncio rápido e libere sua navegação por conta da {escape(company)}.</p>
    <button class="cta" id="startBtn" data-testid="start-free-button">&#9889; GANHAR {minutes} MINUTOS GRÁTIS</button>
  </div>
  {err_block}

  <div class="section-title">Nossos planos <small>&middot; internet que não trava</small></div>
  <div class="plans" data-testid="plans-list">
    {plan_cards}
  </div>

  <div class="foot">
    {escape(company)} &middot; Internet Fibra Ótica<br>
    Atendimento: {escape(settings.get('phone_display') or '')}
  </div>
</div>

<!-- ADVERTISEMENT OVERLAY -->
<div class="adwrap" id="adwrap">
  <div class="adinner">
    <div class="adcard">
      <div class="adbanner">
        <div class="k">PUBLICIDADE &middot; {escape(company)}</div>
        <h2 data-testid="ad-title">{escape(ad_title)}</h2>
        <p>{escape(ad_sub)}</p>
      </div>
      {ad_img_tag}
      <div class="adbody">
        <div class="ring" id="ring">{countdown}</div>
        <div class="adnote" id="adnote">Aguarde o anúncio para liberar sua internet...</div>
        <button class="cta" id="unlockBtn" data-testid="unlock-button" disabled>&#9203; AGUARDE...</button>
        <button class="cta primary" id="backBtn" style="margin-top:10px" data-testid="ad-back-button">Voltar aos planos</button>
      </div>
    </div>
  </div>
</div>

<form name="sendin" id="trialForm" action="{v_link_login}" method="post" style="display:none">
  <input type="hidden" name="dst" value="{v_link_orig}">
  <input type="hidden" name="popup" value="true">
  <input type="hidden" name="username" id="trialUser" value="">
  <input type="hidden" name="password" value="">
</form>

<script>
(function(){{
  var LINK_LOGIN = "{v_link_login}";
  var LINK_ORIG  = "{v_link_orig}";
  var MAC        = "{v_mac}";
  var TRIAL      = "{v_trial}";
  var COUNTDOWN  = {countdown};
  var AD_ENABLED = {str(bool(ad_enabled)).lower()};
  var API_BASE   = "{api_base}";

  // best-effort access logging (works only if API domain is in the walled-garden)
  try {{
    if (API_BASE && navigator.sendBeacon) {{
      navigator.sendBeacon(API_BASE + "/api/public/access",
        JSON.stringify({{mac: MAC, event: "portal_open"}}));
    }}
  }} catch(e){{}}

  var adwrap = document.getElementById('adwrap');
  var ring = document.getElementById('ring');
  var note = document.getElementById('adnote');
  var unlockBtn = document.getElementById('unlockBtn');
  var timer = null;

  function doLogin(){{
    try {{
      if (API_BASE && navigator.sendBeacon) {{
        navigator.sendBeacon(API_BASE + "/api/public/access",
          JSON.stringify({{mac: MAC, event: "free_granted"}}));
      }}
    }} catch(e){{}}
    var user = "T-" + MAC;
    document.getElementById('trialUser').value = user;
    // GET fallback + POST form (trial login)
    var url = LINK_LOGIN + "?dst=" + encodeURIComponent(LINK_ORIG) + "&username=" + encodeURIComponent(user);
    try {{ document.forms['sendin'].submit(); }}
    catch(e) {{ window.location.href = url; }}
  }}

  function startCountdown(){{
    var n = COUNTDOWN;
    ring.textContent = n;
    unlockBtn.disabled = true;
    unlockBtn.innerHTML = "&#9203; AGUARDE...";
    timer = setInterval(function(){{
      n--;
      if (n <= 0) {{
        clearInterval(timer);
        ring.textContent = "\u2713";
        ring.className = "ring done";
        note.textContent = "Pronto! Sua internet está liberada.";
        unlockBtn.disabled = false;
        unlockBtn.innerHTML = "&#9889; LIBERAR MINHA INTERNET";
      }} else {{
        ring.textContent = n;
      }}
    }}, 1000);
  }}

  document.getElementById('startBtn').addEventListener('click', function(){{
    if (TRIAL === 'no') {{
      note.textContent = "";
      alert("Você já utilizou seu tempo grátis hoje. Contrate um de nossos planos!");
      return;
    }}
    if (!AD_ENABLED) {{ doLogin(); return; }}
    adwrap.classList.add('show');
    window.scrollTo(0,0);
    startCountdown();
  }});

  document.getElementById('backBtn').addEventListener('click', function(){{
    if (timer) clearInterval(timer);
    adwrap.classList.remove('show');
    ring.className = "ring"; ring.textContent = COUNTDOWN;
    unlockBtn.disabled = true; unlockBtn.innerHTML = "&#9203; AGUARDE...";
  }});

  unlockBtn.addEventListener('click', function(){{
    if (!unlockBtn.disabled) doLogin();
  }});
}})();
</script>
</body>
</html>"""


def build_status(settings, plans, preview=False):
    color = _color(settings)
    company = settings.get("company_name") or "APL TELECOM"
    if preview:
        u, ip, mac, up, left = "T-00:11:22:33:44:55", "10.5.50.2", "00:11:22:33:44:55", "00:02:11", "00:12:49"
        logout = "#"
    else:
        u, ip, mac, up, left = "$(username)", "$(ip)", "$(mac)", "$(uptime)", "$(session-time-left)"
        logout = "$(link-logout)"
    plan_cards = _plan_cards(settings, plans)
    return f"""<!DOCTYPE html>
<html lang="pt-br"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(company)} &middot; Conectado</title>
<style>{_base_css(color)}
.stat{{background:#fff;border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:0 4px 14px rgba(15,23,42,.05);}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;}}
.kv{{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:12px 14px;}}
.kv .k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;font-weight:700;}}
.kv .v{{font-size:18px;font-weight:800;color:var(--ink);margin-top:2px;}}
.online{{display:inline-flex;align-items:center;gap:8px;color:#0f9d43;font-weight:800;}}
.dot{{width:10px;height:10px;border-radius:50%;background:#22c55e;box-shadow:0 0 0 4px rgba(34,197,94,.2);}}
</style></head><body>
<div class="wrap">
  <div class="topbar"><div class="logo"><span class="mark">A</span><span>{escape(company)}<small>PROVEDOR DE INTERNET</small></span></div></div>
  <div class="stat">
    <div class="online"><span class="dot"></span> Você está conectado</div>
    <div class="grid2">
      <div class="kv"><div class="k">Tempo restante</div><div class="v" data-testid="time-left">{left}</div></div>
      <div class="kv"><div class="k">Tempo online</div><div class="v">{up}</div></div>
      <div class="kv"><div class="k">Seu IP</div><div class="v">{ip}</div></div>
      <div class="kv"><div class="k">Usuário</div><div class="v" style="font-size:13px">{u}</div></div>
    </div>
    <a class="cta primary" style="margin-top:18px;text-decoration:none;display:block" href="{logout}" data-testid="logout-button">Desconectar</a>
  </div>
  <div class="section-title">Gostou? Tenha internet ilimitada <small></small></div>
  <div class="plans">{plan_cards}</div>
  <div class="foot">{escape(company)} &middot; Obrigado por usar nosso Wi-Fi!</div>
</div></body></html>"""


def build_logout(settings, preview=False):
    color = _color(settings)
    company = settings.get("company_name") or "APL TELECOM"
    login_link = "#" if preview else "$(link-login)"
    return f"""<!DOCTYPE html>
<html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(company)} &middot; Desconectado</title>
<style>{_base_css(color)}
.box{{background:#fff;border:1px solid var(--line);border-radius:20px;padding:34px 24px;text-align:center;box-shadow:0 10px 30px rgba(15,23,42,.06);margin-top:30px;}}
.box h2{{font-size:24px;font-weight:900;letter-spacing:-.5px;margin-bottom:8px;}}
.box p{{color:var(--muted);margin-bottom:20px;}}
</style></head><body>
<div class="wrap">
  <div class="topbar"><div class="logo"><span class="mark">A</span><span>{escape(company)}<small>PROVEDOR DE INTERNET</small></span></div></div>
  <div class="box">
    <h2>Você foi desconectado</h2>
    <p>Seu tempo de navegação gratuita terminou ou você saiu da rede.</p>
    <a class="cta primary" style="text-decoration:none;display:block" href="{login_link}" data-testid="reconnect-button">Conectar novamente</a>
  </div>
  <div class="foot">{escape(company)}</div>
</div></body></html>"""


def build_error(settings, preview=False):
    color = _color(settings)
    company = settings.get("company_name") or "APL TELECOM"
    err = "Ocorreu um erro." if preview else "$(error)"
    login_link = "#" if preview else "$(link-login)"
    return f"""<!DOCTYPE html>
<html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(company)} &middot; Erro</title>
<style>{_base_css(color)}
.box{{background:#fff;border:1px solid var(--line);border-radius:20px;padding:34px 24px;text-align:center;box-shadow:0 10px 30px rgba(15,23,42,.06);margin-top:30px;}}
</style></head><body>
<div class="wrap">
  <div class="topbar"><div class="logo"><span class="mark">A</span><span>{escape(company)}<small>PROVEDOR DE INTERNET</small></span></div></div>
  <div class="box">
    <div class="err" style="margin:0 0 18px">&#9888; {err}</div>
    <a class="cta primary" style="text-decoration:none;display:block" href="{login_link}">Tentar novamente</a>
  </div>
</div></body></html>"""


def build_all(settings, plans, ad, preview=False):
    return {
        "login.html": build_login(settings, plans, ad, preview),
        "alogin.html": build_status(settings, plans, preview),
        "status.html": build_status(settings, plans, preview),
        "logout.html": build_logout(settings, preview),
        "error.html": build_error(settings, preview),
    }
