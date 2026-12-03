# Gera as duas LPs a partir do template.html:
#   floripa/index.html  ->  /floripa
#   sp/index.html       ->  /sp
# Uso:  python3 tools/build.py
# Para mudar um texto que vale para as duas, edite template.html.
# Para mudar algo só de uma cidade, edite o dicionário dela aqui embaixo.
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = open(os.path.join(ROOT, 'template.html'), encoding='utf-8').read()

# WhatsApp da secretária (só dígitos, com 55 + DDD). TODO: confirmar o número de SP.
PHONE_FLORIPA = '5548988004296'  # (48) 98800-4296
PHONE_SP = '5548988004296'  # mesmo número da secretária

CHK = '<span class="fear-ico" aria-hidden="true"><svg class="chk" aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><polyline points="8 12.3 10.8 15 16 9.5"/></svg></span>'

def ask_cards(items):
    return '\n'.join(f'<article class="fear"><div class="fear-top">{CHK}<h3>“{q}”</h3></div><p>{a}</p></article>' for q, a in items)

def faq(items):
    return '\n'.join(f'<details><summary>{q}<span class="plus">+</span></summary><p>{a}</p></details>' for q, a in items)

ASK_COMMON_1 = [
    ('Tenho medo de ficar artificial.', 'A Dra. trabalha natural. A ideia é você parecer descansada, não diferente. Antes de decidir qualquer coisa, você vê casos parecidos com o seu.'),
    ('Quero ter uma ideia do valor antes de pagar a avaliação.', 'Faz sentido. A avaliação custa R$ 400 e esse valor é descontado do procedimento se você fechar no mesmo dia. Você sai da consulta com o plano e o valor de cada etapa, e decide com calma.'),
    ('Já fiz antes e não gostei.', 'Você não é a primeira. A Dra. começa olhando o que já foi feito e explica o que dá pra fazer agora.'),
    ('Dói?', 'O seu conforto é prioridade em todo o atendimento. Na avaliação, a Dra. explica como é cada procedimento do seu plano, o que você vai sentir e os cuidados depois.'),
    ('Agora não tenho tempo.', 'O plano pode ser feito por etapas, no seu ritmo. E a avaliação já deixa tudo organizado pra quando você puder começar.'),
]
ASK_PROBLEMA = ('E se eu tiver algum problema depois?', 'Você tem retorno com a Dra. e fala direto com a clínica pelo WhatsApp.')

FAQ_COMMON = [
    ('Quanto custa o tratamento?', 'Depende do que o seu rosto precisa. Na avaliação a Dra. monta o plano e mostra o valor de cada etapa. Você pode começar por uma parte e seguir depois.'),
    ('A avaliação é paga?', 'Sim, R$ 400. Esse valor é descontado do procedimento se você fechar no mesmo dia. Inclui 90 minutos com a Dra., análise da pele por imagem, preparo de pele e o seu plano.'),
    ('Posso pagar no dia?', 'Pra reservar o horário, o pagamento da avaliação é feito antes, por Pix ou cartão.'),
    ('Preciso fazer tudo de uma vez?', 'Não. O plano pode ser feito por etapas.'),
    ('E se eu precisar remarcar?', 'Sem custo, com mais de 24 horas de antecedência. Com menos de 24 horas ou em caso de falta, o valor da avaliação não é devolvido.'),
]

SUB = 'Com o Método 4Beauty, a Dra. Letícia Konishi cuida do seu rosto como um todo: toxina, preenchimento, bioestimulador e pele num plano só, feito pra você e no seu ritmo. '

CITIES = {
    'floripa': dict(
        TITLE='Dra. Letícia Konishi | Avaliação facial em Florianópolis',
        DESC='Rejuvenescer sem deixar de ser você. Avaliação de 90 minutos com a Dra. Letícia Konishi na Trindade, em Florianópolis.',
        HERO_SUB=SUB + 'Em Florianópolis.',
        HERO_EXTRA='',
        ASK_CARDS=ask_cards(ASK_COMMON_1 + [
            ('Moro em outra cidade.', 'A clínica fica na Trindade, em Florianópolis. Se você vem de fora, a gente encaixa a avaliação no dia que fica melhor pra você.'),
            ASK_PROBLEMA]),
        UNIT_IMG='{{A}}assets/clinica/recepcao.jpg',
        UNIT_ALT='Recepção do Instituto LK em Florianópolis',
        UNIT_NAME='Florianópolis · Trindade',
        UNIT_ADDR='Rua Lauro Linhares, 2010, Edifício Comercial São Francisco<br>Sala 704/705, Torre A · Trindade, Florianópolis – SC',
        FAQ=faq(FAQ_COMMON + [('Onde fica a clínica?', 'Na Trindade: Rua Lauro Linhares, 2010, Edifício Comercial São Francisco, Sala 704/705, Torre A.')]),
        WA_PHONE=PHONE_FLORIPA,
        WA_FROM='Vim pelo site',
        CITY_KEY='floripa',
        CITY_NAME='Florianópolis',
        UNIT_LABEL='Florianópolis',
        PH_EX='(48) 99999-9999',
    ),
    'sp': dict(
        TITLE='Dra. Letícia Konishi | Avaliação facial em São Paulo',
        DESC='Rejuvenescer sem deixar de ser você. Avaliação de 90 minutos com a Dra. Letícia Konishi em Perdizes, São Paulo.',
        HERO_SUB=SUB + 'Em São Paulo.',
        HERO_EXTRA='',  # TODO: "A Dra. Letícia atende em São Paulo [dias ou frequência]" -> '<p class="hero-city">...</p>'
        ASK_CARDS=ask_cards(ASK_COMMON_1 + [
            ('A Dra. atende sempre em São Paulo?', 'A Dra. atende em Perdizes. Na hora de agendar, a secretária te passa as próximas datas.'),
            ASK_PROBLEMA]),
        UNIT_IMG='{{A}}assets/clinica/sao-paulo.jpg',
        UNIT_ALT='Consultório da Dra. Letícia',
        UNIT_NAME='São Paulo · Perdizes',
        UNIT_ADDR='Bairro Perdizes<br>São Paulo – SP',  # TODO: endereço completo
        FAQ=faq(FAQ_COMMON + [('Onde fica a clínica?', 'Em Perdizes, São Paulo. Na hora de agendar, a secretária te passa o endereço completo.')]),
        WA_PHONE=PHONE_SP,
        WA_FROM='Vim pelo site de São Paulo',
        CITY_KEY='sp',
        CITY_NAME='São Paulo',
        UNIT_LABEL='São Paulo',
        PH_EX='(11) 99999-9999',
    ),
}

def render(city, asset_prefix):
    out = T
    for k, v in CITIES[city].items():
        out = out.replace('{{' + k + '}}', v)
    out = out.replace('{{A}}', asset_prefix)
    left = [p for p in ('{{',) if p in out]
    if left:
        i = out.index('{{'); sys.exit(f'{city}: placeholder sem valor perto de: {out[i:i+40]}')
    return out

for city in CITIES:
    os.makedirs(os.path.join(ROOT, city), exist_ok=True)
    open(os.path.join(ROOT, city, 'index.html'), 'w', encoding='utf-8').write(render(city, '../'))
    print('ok', city)

# prévia (mesma página de Floripa, com caminhos relativos à raiz) — só para o preview do chat
if '--preview' in sys.argv:
    open(os.path.join(ROOT, 'preview-floripa.html'), 'w', encoding='utf-8').write(render('floripa', ''))
    open(os.path.join(ROOT, 'preview-sp.html'), 'w', encoding='utf-8').write(render('sp', ''))
    print('ok preview')
