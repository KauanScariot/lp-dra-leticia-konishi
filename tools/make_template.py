# Converte o index.html atual (página única) no template.html das LPs por cidade.
# Rodado uma vez; depois disso, edite template.html e rode tools/build.py.
import re, sys
src = open('index.html', encoding='utf-8').read()
s = src

def rep(a, b, cnt=1):
    global s
    if a not in s:
        sys.exit('NÃO ACHEI: ' + a[:90])
    s = s.replace(a, b, cnt)

def cut(a_mark, b_mark, new):
    global s
    a = s.index(a_mark); b = s.index(b_mark, a)
    s = s[:a] + new + s[b:]

SETA = '<span class="seta" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="13 6 19 12 13 18"/></svg></span>'
CHK = '<svg class="chk" aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><polyline points="8 12.3 10.8 15 16 9.5"/></svg>'
NO = '<svg class="chk" aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M9 9l6 6M15 9l-6 6"/></svg>'
PIN = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>'
def btn(label, cls='cta', msg=None):
    m = f" data-msg=\"{msg}\"" if msg else ''
    return f'<button type="button" class="{cls}" data-wa{m}><span>{label}</span>{SETA}</button>'

# ---------- cabeçalho ----------
rep('<title>Dra. Letícia Konishi | Método 4Beauty em Florianópolis e São Paulo</title>', '<title>{{TITLE}}</title>')
s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="{{DESC}}">', s)

# ---------- menu ----------
rep('<a href="#resultados">Resultados</a>\n<a href="#metodo">Método 4Beauty</a>', '<a href="#queixas">O que te incomoda</a>\n<a href="#resultados">Resultados</a>')
rep('<button type="button" class="cta cta-nav light" onclick="openQuiz()">Agendar avaliação</button>', '<button type="button" class="cta cta-nav light" data-wa>Agendar avaliação</button>')
rep('<a class="mlink" href="#resultados" onclick="toggleMenu(false)">Resultados</a>\n<a class="mlink" href="#metodo" onclick="toggleMenu(false)">Método 4Beauty</a>',
    '<a class="mlink" href="#queixas" onclick="toggleMenu(false)">O que te incomoda</a>\n<a class="mlink" href="#resultados" onclick="toggleMenu(false)">Resultados</a>')
s = re.sub(r'<button type="button" class="cta" onclick="toggleMenu\(false\);openQuiz\(\)"><span>Agendar minha avaliação</span>.*?</button>',
           '<button type="button" class="cta" data-wa onclick="toggleMenu(false)"><span>Agendar avaliação</span>' + SETA + '</button>', s, count=1)

# ---------- hero ----------
a = s.index('<div class="hero-text">'); b = s.index('</section>', a)
s = s[:a] + '''<div class="hero-text">
<h1><span class="ln">Firmeza, olhar descansado e menos marcas.</span> <span class="ln">Sem perder o seu rosto.</span></h1>
<p class="sub">{{HERO_SUB}}</p>{{HERO_EXTRA}}
''' + btn('Quero agendar minha avaliação', 'cta light') + '''
<p class="hero-note">Você fala direto com a secretária da Dra. pelo WhatsApp.</p>
<ul class="hero-seals"><li><b>5,0</b> no Google <span>(159 avaliações)</span></li><li><b>+5.000</b> pacientes</li><li><b>10 anos</b> de estética facial</li></ul>
</div>
</div>
''' + s[b:]

# ---------- O que te incomoda (nova) + resultados + já fez procedimento ----------
QX = [('Flacidez', 'flacidez', 'O rosto parece mais cansado do que você se sente. Aquela sensação de que tudo desceu um pouco.'),
      ('Marcas de expressão', 'marcas de expressão', 'A testa marcada que aparece em toda foto, mesmo com o rosto relaxado.'),
      ('Olheiras', 'olheiras', 'Dorme bem e o olhar continua com cara de cansaço.'),
      ('Lábios', 'lábios', 'Mais contorno e hidratação, sem aquele exagero que todo mundo percebe.'),
      ('Contorno do rosto', 'contorno do rosto', 'Queixo, maçã do rosto e mandíbula com mais definição e simetria.'),
      ('Pele', 'pele', 'Textura, poros, manchas e aquele viço que foi embora.')]
cards = '\n'.join(f'<article class="qx"><h3>{t}</h3><p>{d}</p><button type="button" class="qx-btn" data-wa data-caso="{k}"><span>Ver casos parecidos</span>{SETA}</button></article>' for t, k, d in QX)
QUEIXAS = f'''<!-- O QUE TE INCOMODA -->
<section id="queixas" class="s-paper">
<div class="wrap">
<div class="sec-head c"><h2 class="big two-m">O que te incomoda <em>hoje?</em></h2><p class="lead">Toca no que mais parece com você e a gente te mostra casos de pacientes com a mesma queixa.</p></div>
<div class="qxs">
{cards}
</div>
</div>
</section>

'''
rep('<!-- 1. RESULTADOS: carrossel infinito, passa sozinho -->', QUEIXAS + '<!-- 1. RESULTADOS: carrossel infinito, passa sozinho -->')
rep('<h2 class="big rs-t two">Antes e depois <em>de pacientes reais.</em></h2>', '<h2 class="big rs-t two-m">Pacientes reais <em>da Dra. Letícia</em></h2>')
REFAZER = '''<!-- JÁ FEZ PROCEDIMENTO -->
<section class="s-paper">
<div class="wrap redo">
<h2 class="big two">Já fez procedimento <em>e não ficou como queria?</em></h2>
<div class="redo-tx">
<p>Muita gente chega aqui depois de um botox que deixou a expressão estranha ou de um preenchimento que mudou de lugar. E aí bate o medo de fazer de novo.</p>
<p>Na avaliação, a Dra. olha o que você já fez, entende o que te incomodou e só indica o que faz sentido pro seu rosto. Sem pressa pra fechar nada.</p>
''' + btn('Quero uma avaliação com a Dra.') + '''
</div>
</div>
</section>

'''
rep('<!-- 2. O QUE TE SEGURA -->', REFAZER + '<!-- 2. O QUE TE SEGURA -->')

# ---------- perguntas antes de agendar ----------
a = s.index('<div class="fears">'); b = s.index('</div>\n</div>\n</section>', a)
s = s[:a] + '<div class="fears">\n{{ASK_CARDS}}\n' + s[b:]
rep('<h2 class="big two">É normal ter receios. <em>Eu cuido de cada um deles.</em></h2>', '<h2 class="big two">O que quase todo mundo pergunta <em>antes de agendar</em></h2>')

# ---------- método ----------
rep('<h2 class="big two-m">Quatro pilares. <em>Um rosto inteiro.</em></h2>', '<h2 class="big two">Quatro cuidados, <em>um plano pro rosto inteiro.</em></h2>')
rep('<p class="lead">O Método 4Beauty une os quatro tratamentos num plano só, feito para o seu rosto.</p>', '<p class="lead">Tratar só uma ruga resolve por pouco tempo. O Método 4Beauty, criado pela Dra. Letícia, olha o rosto todo e junta o que ele precisa num plano só.</p>')
rep('<h3>Toxina botulínica</h3><p>Descansa o olhar e suaviza as linhas.</p>', '<h3>Toxina botulínica</h3><p>Pra testa, olhos e marcas de expressão. Relaxa sem congelar.</p>')
rep('<h3>Preenchimento</h3><p>Devolve estrutura, contorno e proporção.</p>', '<h3>Preenchimento</h3><p>Pra contorno, lábios, olheiras e o volume que se perdeu com o tempo.</p>')
rep('<h3>Bioestimulador</h3><p>Estimula o seu próprio colágeno.</p>', '<h3>Bioestimulador de colágeno</h3><p>Pra firmeza e flacidez. Faz a pele voltar a produzir colágeno.</p>')
rep('<h3>Gerenciamento de pele</h3><p>Viço, textura e qualidade de pele.</p>', '<h3>Gerenciamento de pele</h3><p>Pra textura, manchas e viço.</p>')
s = re.sub(r'<button type="button" class="cta" onclick="openQuiz\(\)"><span>Quero o meu plano 4Beauty</span>.*?</button>', btn('Quero o meu plano 4Beauty'), s, count=1)

# ---------- avaliação ----------
rep('<div class="stk"><h2 class="big two">Como vai funcionar <em>sua consulta</em></h2></div>',
    '<div class="stk"><h2 class="big two">Como é <em>a sua avaliação</em></h2><p class="lead">São 90 minutos com a Dra. Letícia, só pra você.</p></div>')
STEPS = {'Escuta': ('A Dra. te escuta', 'O que te incomoda, o que você já fez e o que você não quer de jeito nenhum.'),
         'Análise facial com Visium': ('Análise da pele por imagem', 'Um scanner facial mostra o que o espelho não mostra: manchas, poros, textura e sinais de envelhecimento.'),
         'Preparo de pele': ('Preparo da pele', 'Com produtos Anna Pegova.'),
         'Casos parecidos com o seu': ('Casos parecidos com o seu', 'Pra você ver onde dá pra chegar.'),
         'O seu planejamento 4Beauty': ('O seu plano 4Beauty', 'Com o que fazer, em que ordem e o valor de cada etapa.')}
for old, (t, d) in STEPS.items():
    s = re.sub(r'<div class="jcard"><h3>' + re.escape(old) + r'</h3><p>.*?</p></div>', f'<div class="jcard"><h3>{t}</h3><p>{d}</p></div>', s, count=1)
a = s.index('</ol>', s.index('<ol id="jlist">'))
s = s[:a] + '</ol>\n<p class="j-end">Você sai sabendo exatamente o que fazer, mesmo que decida começar depois.</p>' + s[a + 5:]

# ---------- depoimentos ----------
rep('<h2 class="big two">Depoimentos <em>das minhas pacientes</em></h2>', '<h2 class="big two-m">Quem passou pela Dra. <em>indica</em></h2>')

# ---------- sobre ----------
s = re.sub(r'<p class="ab-desc">.*?</p>', '<p class="ab-desc">Há 10 anos a Dra. Letícia cuida de rostos. Já atendeu mais de 5.000 pacientes, criou o Método 4Beauty e hoje também ensina: é professora universitária e já formou mais de 4.000 profissionais. É speaker da Pharmaesthetics e tem certificações internacionais.</p>\n<p class="ab-desc">Na clínica, o que ela mais escuta é “não quero ficar diferente”. E é assim que ela trabalha.</p>', s, count=1)
rep('<small>Acompanhe o trabalho dela</small>', '<small>Acompanhe o trabalho dela no Instagram</small>')

# ---------- é pra você ----------
YES = ['Você quer resultado natural, que ninguém aponta.', 'Já fez procedimento e quer acertar desta vez.', 'Quer cuidar de firmeza e pele, não só de uma ruga.', 'Prefere sair da consulta com um plano claro e com os valores.', 'Gosta de ser atendida com calma.']
NOT = ['Você procura só o menor preço.', 'Quer uma mudança radical no rosto.', 'Quer um procedimento isolado sem passar por avaliação.']
a = s.index('<div class="yes">'); b = s.index('</div>\n</div>\n</div>\n</section>', a)
s = s[:a] + '<div class="yes">\n<h3>É pra você se…</h3>\n<ul>\n' + '\n'.join(f'<li>{CHK}<span>{t}</span></li>' for t in YES) + '\n</ul>\n</div>\n<div class="no">\n<h3>Talvez não seja se…</h3>\n<ul>\n' + '\n'.join(f'<li>{NO}<span>{t}</span></li>' for t in NOT) + '\n</ul>\n' + s[b:]
rep('<h2 class="big two-m">O 4Beauty <em>é para você?</em></h2>', '<h2 class="big two-m">O 4Beauty <em>é pra você?</em></h2>')

# ---------- endereço + FAQ ----------
a = s.index('<div class="sec-head c"><h2 class="big two">Dois endereços'); b = s.index('<div class="faq-wrap">', a)
s = s[:a] + '''<div class="sec-head c"><h2 class="big two-m">Onde fica <em>a clínica</em></h2></div>
<div class="units one">
<article class="unit">
<div class="unit-ph"><img src="{{UNIT_IMG}}" alt="{{UNIT_ALT}}" loading="lazy"></div>
<div class="unit-tx"><h3>{{UNIT_NAME}}</h3><p class="unit-ad">''' + PIN + '''<span>{{UNIT_ADDR}}</span></p></div>
</article>
</div>
''' + s[b:]
a = s.index('<div class="faq">'); b = s.index('</div>\n</div>\n</div>\n</section>', a)
s = s[:a] + '<div class="faq">\n{{FAQ}}\n' + s[b:]

# ---------- chamada final ----------
rep('<footer>', '''<!-- CHAMADA FINAL -->
<section class="final on-dark">
<div class="wrap">
<h2 class="big two-m">Me conta <em>o que te incomoda.</em></h2>
<p class="lead">A gente te mostra casos parecidos com o seu e encontra um horário com a Dra.</p>
''' + btn('Falar com a secretária da Dra.', 'cta light') + '''
<p class="final-note">Leva menos de 1 minuto.</p>
</div>
</section>

<footer>''')

# ---------- barra fixa ----------
rep('<div class="sbar-txt"><strong>Avaliação individual</strong><span>Leva menos de 1 minuto</span></div>\n<button type="button" class="sbar-btn" onclick="openQuiz()">Agendar</button>',
    '<div class="sbar-txt"><strong>Avaliação com a Dra.</strong><span>Direto no WhatsApp</span></div>\n<button type="button" class="sbar-btn" data-wa>Agendar avaliação</button>')

# ---------- tira o questionário ----------
a = s.index('<!-- QUESTIONÁRIO -->'); b = s.index('<script>', a)
s = s[:a] + s[b:]
a = s.index('/* ===== QUESTIONÁRIO ===== */'); b = s.index('/* mobile: espaços e botões */', a)
s = s[:a] + s[b:]
a = s.index('// ===== CONFIGURAÇÃO ====='); b = s.index('function toggleMenu', a)
s = s[:a] + '''// ===== CONFIGURAÇÃO (gerada pelo tools/build.py) =====
// Todos os botões com data-wa abrem o WhatsApp com a mensagem já escrita.
var WA_PHONE = '{{WA_PHONE}}';
var WA_FROM = '{{WA_FROM}}';  // "Vim pelo site" ou "Vim pelo site de São Paulo"

''' + s[b:]
a = s.index('function wa(unit, text)'); b = s.index('// barra fixa do mobile', a)
s = s[:a] + '''function waLink(msg){ return 'https://wa.me/' + WA_PHONE + '?text=' + encodeURIComponent(msg); }
function waMsg(el){
  var caso = el.getAttribute('data-caso');
  if (caso) return 'Oi! ' + WA_FROM + ' e queria ver casos de ' + caso;
  return el.getAttribute('data-msg') || ('Oi! ' + WA_FROM + ' e queria agendar minha avaliação');
}
document.addEventListener('click', function(e){
  var el = e.target.closest('[data-wa]'); if (!el) return;
  var msg = waMsg(el), url = waLink(msg);
  if (window.dataLayer) window.dataLayer.push({ event:'clique_whatsapp', cidade:'{{CITY_KEY}}', botao:(el.textContent || '').trim().slice(0,60), queixa:el.getAttribute('data-caso') || '' });
  var w = window.open(url, '_blank', 'noopener'); if (!w) location.href = url;
});

''' + s[b:]
rep("function sbarTick(){ var busy = !document.getElementById('quiz').hidden; sbar.classList.toggle('show', !busy && window.scrollY > window.innerHeight * 0.55); }",
    "function sbarTick(){ sbar.classList.toggle('show', window.scrollY > window.innerHeight * 0.55); }")

# ---------- CSS novo ----------
rep('/* ===== BARRA FIXA (MOBILE) ===== */', '''/* ===== HERO: nota e selos ===== */
.hero-note{margin-top:14px;font-size:14px;color:rgba(255,248,240,.72)}
.hero-city{margin-top:12px;font-size:15px;font-weight:600;color:var(--gold)}
.hero-seals{list-style:none;margin:26px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px 22px;font-size:14px;color:rgba(255,248,240,.8)}
.hero-seals li{display:flex;align-items:baseline;gap:5px}
.hero-seals b{color:var(--gold);font-weight:600}
.hero-seals li+li::before{content:"";width:4px;height:4px;border-radius:999px;background:rgba(242,194,154,.5);margin-right:14px;align-self:center}
@media (max-width:1000px){.hero-seals{justify-content:center}}
@media (max-width:420px){.hero-seals li+li::before{display:none}.hero-seals{gap:6px 14px}}

/* ===== O QUE TE INCOMODA ===== */
.qxs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.qx{border-radius:22px;padding:28px 26px;background:#fff;border:1px solid var(--line);box-shadow:0 10px 30px rgba(74,50,38,.05);display:flex;flex-direction:column;gap:10px;transition:transform .25s ease,border-color .25s ease}
.qx:hover{transform:translateY(-3px);border-color:rgba(107,74,55,.35)}
.qx h3{font-size:clamp(24px,2.1vw,30px);line-height:1.1;color:var(--ink)}
.qx p{flex:1;font-size:15.5px;line-height:1.6;color:var(--text)}
.qx-btn{align-self:flex-start;margin-top:8px;display:inline-flex;align-items:center;gap:10px;min-height:46px;padding:0 6px 0 18px;border-radius:999px;border:1px solid rgba(107,74,55,.35);background:transparent;color:var(--brown);font-family:var(--sans);font-size:14px;font-weight:600;cursor:pointer;transition:background .2s,color .2s}
.qx-btn .seta{width:34px;height:34px;border-radius:999px;background:var(--brown);display:flex;align-items:center;justify-content:center}
.qx-btn .seta svg{stroke:#FFF8F0;width:15px;height:15px}
.qx-btn:hover{background:var(--brown);color:#FFF8F0}
.qx-btn:hover .seta{background:#FFF8F0}.qx-btn:hover .seta svg{stroke:var(--brown)}
@media (max-width:960px){.qxs{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:600px){.qxs{grid-template-columns:1fr}.qx{padding:24px 22px}}

/* ===== JÁ FEZ PROCEDIMENTO ===== */
.redo{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:64px;align-items:center}
.redo-tx{display:flex;flex-direction:column;gap:18px}
.redo-tx p{font-size:17.5px;line-height:1.7;color:var(--text)}
.redo-tx .cta{align-self:flex-start;margin-top:8px}
@media (max-width:900px){.redo{grid-template-columns:1fr;gap:28px;text-align:center}.redo-tx .cta{align-self:center}}

/* ===== PERGUNTAS ANTES DE AGENDAR (7 cards) ===== */
.fear p{flex:1}
@media (min-width:961px){.fears .fear:last-child:nth-child(3n+1){grid-column:1/-1}}
@media (min-width:601px) and (max-width:960px){.fears .fear:last-child:nth-child(2n+1){grid-column:1/-1}}

/* ===== AVALIAÇÃO: fecho ===== */
.stk .lead{margin-top:18px;color:rgba(255,248,240,.82)}
.j-end{margin:28px 0 0 56px;font-size:17px;line-height:1.6;color:var(--gold)}
@media (max-width:860px){.j-end{margin-left:0;text-align:center}}

/* ===== ENDEREÇO: um card só ===== */
.units.one{grid-template-columns:minmax(0,1fr);max-width:620px;margin-left:auto;margin-right:auto}

/* ===== CHAMADA FINAL ===== */
.final-note{font-size:14px;color:rgba(255,248,240,.65)}

/* ===== BARRA FIXA (MOBILE) ===== */''')
rep('.sbar-btn{flex:none;border:0;cursor:pointer;min-height:52px;padding:0 20px;', '.sbar-btn{flex:none;border:0;cursor:pointer;min-height:52px;padding:0 18px;')

# caminhos dos arquivos: viram {{A}}assets/ (../assets/ nas páginas por cidade)
s = s.replace('assets/', '{{A}}assets/')
s = s.replace('{{A}}assets/clinica/recepcao.jpg (Florianópolis) e {{A}}assets/clinica/sao-paulo.jpg (São Paulo)', 'assets/clinica/recepcao.jpg (Florianópolis) e assets/clinica/sao-paulo.jpg (São Paulo)')
assert 'openQuiz' not in s, 'sobrou openQuiz'
open('template.html', 'w', encoding='utf-8').write(s)
print('template.html ok', len(s))
