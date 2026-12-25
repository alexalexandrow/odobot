// README artwork uses the same fixed data and message templates as the catalog.
export function readmeArt(name, icon, pairs, languages, escape) {
  const localized = name === "languages";
  const names = new Intl.DisplayNames(["en"], { type: "language" });
  const choices = Object.entries(languages).map(([code, native]) =>
    `<li><span>${escape(code.toUpperCase())}</span><div>${escape(native)}
      <small>${escape(names.of(code))}</small></div></li>`).join("");
  const conversation = pairs.map(([cmd, reply]) =>
    `<code>${escape(cmd)}</code><div class="reply">${escape(reply)}</div>`).join("");
  const logo = `<img alt="" src="data:image/png;base64,${icon}">`;
  return `<!doctype html><html lang="en"><meta charset="utf-8"><style>
    *{box-sizing:border-box}
    body{margin:0;width:1280px;height:800px;font:24px/1.42 "Noto Sans",sans-serif;
      color:#f7ffff;background:radial-gradient(ellipse at 87% 56%,#105965,#082c3e 55%,#061d30);
      display:grid;grid-template-columns:450px 1fr;gap:46px;padding:0 66px;align-items:center}
    svg{position:absolute;bottom:0;left:0;z-index:-1}
    section img{width:96px;border-radius:25%;display:block;margin-bottom:32px}
    strong{color:#75e4c8;letter-spacing:3px;font-size:17px}
    h1{font-size:56px;letter-spacing:-2.7px;line-height:1.07;margin:18px 0 28px}
    em{font-style:normal;color:#82ecd0}
    p{margin:0;color:#cee3ec;line-height:1.48;font-size:26px;max-width:415px}
    article{border-radius:34px;background:#e8f4f3;color:#0d3140;
      box-shadow:0 24px 64px #00152155;overflow:hidden}
    header{background:white;padding:22px 32px;display:flex;align-items:center;gap:16px;
      font-size:26px;font-weight:bold}
    header img{width:54px;border-radius:50%}
    header small{margin-left:auto;font-size:16px;letter-spacing:1.5px;color:#527580}
    main{padding:30px;display:grid;gap:16px;
      background:radial-gradient(#9fcac96b 1px,transparent 1.6px) 0 0/19px 19px}
    code,.reply{box-shadow:0 3px 4px #07394112;padding:16px 21px}
    code{font:24px/1.4 monospace;color:white;background:#096367;
      border-radius:22px 22px 4px 22px;justify-self:end}
    .reply{position:relative;max-width:92%;background:white;justify-self:start;
      border-radius:22px 22px 22px 4px}
    .reply + code{margin-top:12px}
    .saved{padding-left:60px}
    .saved:before{content:"✓";position:absolute;left:18px;top:17px;background:#d6f7ed;
      color:#00745e;font-weight:bold;width:32px;text-align:center;border-radius:50%}
    footer{text-align:center;color:#476971;font-size:17px;padding-bottom:22px}
    ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:12px}
    li{display:flex;align-items:center;gap:16px;padding:9px 18px;font-weight:bold;
      background:white;border-radius:16px;box-shadow:0 2px 3px #00233110}
    li span{font:bold 20px/48px monospace;text-align:center;width:48px;color:#07695e;
      background:#dcf5ee;border-radius:14px}
    li small{display:block;color:#53717e;font-size:17px;font-weight:normal}
    article:has(ul) main{padding:21px 30px;gap:12px} article:has(ul) .reply{font-size:21px;max-width:100%} article:has(ul) header{padding:16px 32px}
    </style>
    <svg width="650" height="200" viewBox="0 0 650 200" fill="none">
      <defs><path id="road" d="M-30 98H170Q210 98 246 135T315 170H395Q432 170 470 100T542 42H650"/></defs><use href="#road" stroke="#154353" stroke-width="46"/>
      <use href="#road" stroke="#51828a" stroke-width="3" stroke-dasharray="15 13"/>
      <circle cx="128" cy="98" r="13" fill="#ffb521" stroke="#102e40" stroke-width="5"/>
      <circle cx="395" cy="170" r="13" fill="#73e8ce" stroke="#102e40" stroke-width="5"/>
    </svg>
    <section>${logo}<strong>ODOBOT · LUBELOGGER</strong>
    <h1>${localized ? 'One garage.<br><em>Eight languages.</em>' : 'From the pump<br><em>to your logbook.</em>'}</h1>
    <p>${localized ? 'Each driver can choose a language for replies, buttons and reports with /lang.' : 'Log fuel and mileage in Telegram. OdoBot saves each entry in LubeLogger.'}</p></section>
    <article><header>${logo}OdoBot<small>TELEGRAM</small></header>
    <main>${localized ? conversation + '<ul>'+choices+'</ul>' : conversation.replaceAll('<div class="reply">✓ ', '<div class="reply saved">')}</main>
    <footer>${localized ? 'Language menu · Illustration' : 'Illustration · Sample data'}</footer></article></html>`;
}
