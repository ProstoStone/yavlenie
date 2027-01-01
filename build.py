#!/usr/bin/env python3
"""Static bilingual publisher; optional reading theme; automatic bilingual PDF editions."""
from pathlib import Path
import json,re,html,shutil
from pdf_export import create_pdf, pdf_path
from datetime import date,datetime,timezone
from email.utils import format_datetime
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'dist'
BASE='https://prostostone.github.io/yavlenie/'
PREFIX='/yavlenie/'
SOURCE='https://prostostone.github.io/Monophenomenalism/index.html'
SOURCE_BASE=SOURCE.rsplit('/',1)[0]+'/'
PROJECT_CATALOGUE='https://prostostone.github.io/'
PROJECT_INDEX='https://prostostone.github.io/llms.txt'
PORTAL_RETURN_SCRIPT='https://prostostone.github.io/portal-return.js?v=floating-20261224'
def project_catalogue(lang):return PROJECT_CATALOGUE+('en/' if lang=='en' else '')
E=html.escape
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir();shutil.copytree(ROOT/'assets',OUT/'assets')
def write(path,text):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
def local(lang,path=''):return ('en/' if lang=='en' else '')+path
def url(lang,path=''):return BASE+local(lang,path)
def href(lang,path=''):return PREFIX+local(lang,path)
def tr(lang,ru,en):return en if lang=='en' else ru
def name(lang):return tr(lang,'Явление','Phenomenon')
def inline(s):
 s=E(s)
 s=re.sub(r'\[([^\]]+)\]\((https://[^\s)]+|/[^\s)]+|#[^\s)]+)\)',r'<a href="\2">\1</a>',s)
 s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
 return re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<em>\1</em>',s)
# Daoism citations use Latin/Cyrillic labels and grouped references in plain text.
# Keep the text export and visible punctuation intact; assign identical ASCII
# destination IDs in both languages, retaining existing numeric and A/B IDs.
DAOISM_REF_LABEL=r'(?:[A-BАБ]|[1-9]|[MМ][1-3]|[RР][1-4])'
DAOISM_REF_GROUP=re.compile(r'\[('+DAOISM_REF_LABEL+r'(?:; '+DAOISM_REF_LABEL+r'|–'+DAOISM_REF_LABEL+r')*)\]')
def daoism_ref_id(label):
 return 'ref-'+label.translate(str.maketrans('АБМР','ABMR'))
def daoism_ref_links(markup):
 def group(match):
  return '['+re.sub(DAOISM_REF_LABEL,lambda m:f'<a href="#{daoism_ref_id(m[0])}">{m[0]}</a>',match[1])+']'
 return DAOISM_REF_GROUP.sub(group,markup)
def render(body,lang,slug=None):
 result=[];toc=[]
 daoism=slug=='daoism-monophenomenalism'
 boundaries=slug=='monophenomenalism-boundaries'
 ref_entry=re.compile(r'^\[('+DAOISM_REF_LABEL+r')\] ') if daoism else re.compile(r'^\[([A-CАБВ]|\d+)\] ' if boundaries else r'^\[([A-C]|\d+)\] ')
 for block in body.strip().split('\n\n'):
  block=block.strip()
  if not block:continue
  if re.match(r'^#{2,4} ',block):
   marks,title=block.split(' ',1);level=len(marks);title=title.strip()
   ident=f'section-{len(toc)+1}' if level<=3 else f'subsection-{len(result)+1}'
   if level<=3:toc.append((ident,title))
   result.append(f'<h{level} id="{ident}">{inline(title)}</h{level}>')
  elif re.fullmatch(r'\{\{figure:[1-4]\}\}',block):
   n=block[9];result.append((ROOT/f'templates/gradient-{n}{".en" if lang=="en" else ""}.html').read_text())
  elif re.match(r'^\d+\. ',block):result.append('<ol>'+''.join('<li>'+inline(re.sub(r'^\d+\. ','',x))+'</li>' for x in block.splitlines())+'</ol>')
  elif ref_entry.match(block):
   ref=ref_entry.match(block)[1];ident=daoism_ref_id(ref) if daoism else 'ref-'+(ref.translate(str.maketrans('АБВ','ABC')) if boundaries else ref)
   result.append(f'<p id="{ident}">'+inline(block)+'</p>')
  elif block.startswith('> '):result.append('<blockquote><p>'+inline(block[2:])+'</p></blockquote>')
  else:
   markup=inline(block.replace('\n',' '))
   result.append('<p>'+(daoism_ref_links(markup) if daoism else markup)+'</p>')
 return '\n'.join(result),toc
ORDER=['start','freedom','after-ubermensch','nihilism-without-verdict','weightlessness','mistakes','fear','bol-ne-vydumka','yavlenie-chto-znachit-eto-slovo','odno-ne-znachit-odinakovo','gradient','glossary','ya-mir-drugie','advaita-monophenomenalism','buddhism-monophenomenalism','zen-monophenomenalism','ya-ne-nuzhno-ustranyat','daoism-monophenomenalism','monophenomenalism-boundaries','about']
RELATED={'yavlenie-chto-znachit-eto-slovo':['odno-ne-znachit-odinakovo','start','glossary'],'ya-mir-drugie':['advaita-monophenomenalism','start','glossary'],'freedom':['after-ubermensch','weightlessness','nihilism-without-verdict'],'after-ubermensch':['nihilism-without-verdict','weightlessness','freedom'],'nihilism-without-verdict':['weightlessness','after-ubermensch','freedom'],'weightlessness':['after-ubermensch','nihilism-without-verdict','freedom'],'mistakes':['bol-ne-vydumka','freedom','fear'],'fear':['freedom','bol-ne-vydumka','mistakes'],'bol-ne-vydumka':['odno-ne-znachit-odinakovo','gradient','glossary'],'odno-ne-znachit-odinakovo':['yavlenie-chto-znachit-eto-slovo','gradient','start'],'gradient':['odno-ne-znachit-odinakovo','bol-ne-vydumka','glossary'],'start':['freedom','odno-ne-znachit-odinakovo','glossary'],'glossary':['gradient','bol-ne-vydumka','start'],'advaita-monophenomenalism':['buddhism-monophenomenalism','start','glossary'],'buddhism-monophenomenalism':['zen-monophenomenalism','advaita-monophenomenalism','glossary'],'zen-monophenomenalism':['daoism-monophenomenalism','buddhism-monophenomenalism','advaita-monophenomenalism'],'ya-ne-nuzhno-ustranyat':['freedom','ya-mir-drugie','start'],'daoism-monophenomenalism':['monophenomenalism-boundaries','zen-monophenomenalism','ya-ne-nuzhno-ustranyat'],'monophenomenalism-boundaries':['daoism-monophenomenalism','advaita-monophenomenalism','buddhism-monophenomenalism'],'about':['start','glossary','gradient']}
items=[]
for lang in ('ru','en'):
 for p in sorted((ROOT/'content'/('en' if lang=='en' else '')).glob('*.md')):
  title,desc,kind,published,body=p.read_text().split('\n',4);date.fromisoformat(published)
  slug=p.stem;assert re.fullmatch(r'[a-z0-9-]+',slug)
  items.append(dict(slug=slug,title=title,description=desc,kind=kind,date=published,body=body.strip(),lang=lang,url=url(lang,slug+'/'),text_url=url(lang,'text/'+slug+'.txt'),pdf_url=BASE+pdf_path(lang,slug),minutes=max(1,round(len(body.split())/180))))
  if slug=='ya-mir-drugie':items[-1]['author']=tr(lang,'Роман Дудников','Roman Dudnikov')
by={(a['lang'],a['slug']):a for a in items}
assert {a['slug'] for a in items if a['lang']=='ru'}=={a['slug'] for a in items if a['lang']=='en'}
def sources(lang):
 suffix='_en' if lang=='en' else ''
 return [(tr(lang,'Модель явления','Model of the Phenomenon'),SOURCE_BASE+f'model{suffix}.html'),(tr(lang,'Монофеноменализм','Monophenomenalism'),SOURCE_BASE+f'monophenomenalism{suffix}.html'),(tr(lang,'Рабочая карта','Working Map'),SOURCE_BASE+f'working_map{suffix}.html')]
def local_editions(lang):
 return [{'title':w['title'][lang],'html':url(lang,'works/'+w['slug']+'/'),'txt':url(lang,'text/work-'+w['slug']+'.txt'),'pdf':BASE+pdf_path(lang,'work-'+w['slug']),'official_html':SOURCE_BASE+w['stem']+('_en' if lang=='en' else '')+'.html','status':'verbatim reading edition'} for w in WORKS]
def source_links(lang):
 # The article's navigation is local-first. The official publication remains a separate citation.
 local_links=' · '.join(f'<a href="{e["html"]}">{E(e["title"])}</a>' for e in local_editions(lang))
 official_links=' · '.join(f'<a href="{u}">{t} ↗</a>' for t,u in sources(lang))
 return '<p>'+local_links+'</p><p>'+tr(lang,'Официальные публикации:','Official publications:')+' '+official_links+'</p>'
def ecosystem_footer(lang):
 root=PROJECT_CATALOGUE
 local_links=[
  (tr(lang,'Словарь','Glossary'),href(lang,'glossary/')),
  (tr(lang,'Текстовый каталог','Text catalogue'),href(lang,'catalog/')),
  ('RSS',url(lang,'feed.xml')),
  (tr(lang,'О материалах','About the articles'),href(lang,'about/')),
 ]
 groups=[
  (tr(lang,'Экосистема','Ecosystem'),[
   (tr(lang,'Все проекты','All projects'),project_catalogue(lang)),
   (tr(lang,'Основные работы','Original works'),SOURCE),
   (tr(lang,'Карта смыслов','Semantic Map'),root+'map/'+tr(lang,'','en.html')),
   (tr(lang,'Задай вопрос','Ask a Question'),root+'search/'),
  ]),
  (tr(lang,'Публикации','Publications'),[
   (tr(lang,'Полные тексты','Full texts'),SOURCE_BASE+'texts.html'),
   ('preprints.ru',SOURCE_BASE+'preprints.html'),
   ('Zenodo',SOURCE_BASE+'zenodo.html'),
   ('PhilArchive',SOURCE_BASE+'philarchive.html'),
   ('ORCID','https://orcid.org/0009-0003-2894-7386'),
   ('PhilPeople','https://philpeople.org/profiles/roman-dudnikov'),
  ]),
  (tr(lang,'Для ИИ','For AI'),[
   ('AI RU',root+'ai_guide_ru.txt'),
   ('AI EN',root+'ai_guide_en.txt'),
   ('TXT',PROJECT_INDEX),
   ('JSON',root+'projects/catalog.json'),
   ('Workspace',root+'workspace/#lang='+lang+'&section=start'),
  ]),
 ]
 def link(label,address):
  external=' target="_blank" rel="noopener noreferrer"' if address.startswith(('https://orcid.org/','https://philpeople.org/')) else ''
  return f'<a href="{E(address,quote=True)}"{external}>{E(label)}</a>'
 note=tr(lang,'Монофеноменализм и Модель явления<br>в вопросах повседневной жизни.','Monophenomenalism and Model of the Phenomenon<br>through everyday questions.')
 common=''.join(f'<nav class="es-footer-group" aria-label="{E(label)}"><span class="es-footer-label">{E(label)}</span><div class="es-footer-links">'+''.join(link(*item) for item in links)+'</div></nav>' for label,links in groups)
 tools=f'<div class="ecosystem-footer-tools"><nav class="es-footer-tools-links" aria-label="{tr(lang,"Ссылки проекта","Project links")}">'+''.join(link(*item) for item in local_links)+f'</nav><a class="es-footer-to-top" href="#top">{tr(lang,"Наверх ↑","Back to top ↑")}</a></div>'
 return tools+f'<footer class="ecosystem-footer"><div class="es-footer-local"><strong class="es-footer-local-title">{name(lang)}</strong><p class="es-footer-local-note">{note}</p></div><div class="es-footer-common">'+common+'</div></footer>'
def layout(lang,title,desc,path,content,schema,text_path=None,noindex=False,pdf_url=None):
 theme_script=(ROOT/'assets/theme.js').read_text()
 n=name(lang);other='en' if lang=='ru' else 'ru';canonical=url(lang,path)
 alts='' if noindex else ''.join(f'<link rel="alternate" hreflang="{l}" href="{url(l,path)}">' for l in ('ru','en'))+f'<link rel="alternate" hreflang="x-default" href="{url("ru",path)}">'
 return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} - {n}</title><meta name="description" content="{E(desc,quote=True)}"><meta name="robots" content="{'noindex,follow' if noindex else 'index,follow,max-snippet:-1,max-image-preview:large'}"><link rel="canonical" href="{canonical}">{alts}
<script id="reading-theme">{theme_script}</script>
<link rel="icon" type="image/svg+xml" sizes="any" href="{PREFIX}assets/favicon.svg?v=ya-rounded-20261224">
<link rel="stylesheet" href="{PREFIX}assets/style.css?v={'hero-gradient-20261226' if not path else 'portal-return-overlay-20261224'}"><link rel="stylesheet" href="{PREFIX}assets/illustrations.css">
<link rel="stylesheet" href="https://prostostone.github.io/assets/ecosystem-footer.css?v=2">
<style>.ecosystem-footer-tools{{max-width:1224px;margin-inline:auto;color:var(--muted)}}@media(max-width:1000px){{.ecosystem-footer-tools{{margin-inline:48px}}}}@media(max-width:680px){{.ecosystem-footer-tools{{margin-inline:22px}}}}</style>
{f'<script defer src="{PREFIX}assets/reader-audio.js?v=audio-reader-20261112"></script>' if text_path else ''}
<script defer src="{PORTAL_RETURN_SCRIPT}"></script>
<link rel="alternate" type="application/rss+xml" title="{n}" href="{url(lang,'feed.xml')}">
<link rel="alternate" type="text/plain" title="AI reading guide" href="{url(lang,'ai_guide.txt')}">
<link rel="alternate" type="text/plain" title="Machine-readable index" href="{url(lang,'llms.txt')}">
{f'<link rel="alternate" type="text/plain" href="{text_path}">' if text_path else ''}
{f'<link rel="alternate" type="application/pdf" href="{pdf_url}">' if pdf_url else ''}
<meta property="og:type" content="{'article' if text_path else 'website'}"><meta property="og:title" content="{E(title,quote=True)}"><meta property="og:description" content="{E(desc,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:locale" content="{'en_US' if lang=='en' else 'ru_RU'}"><meta property="og:locale:alternate" content="{'ru_RU' if lang=='en' else 'en_US'}"><meta property="og:site_name" content="{n}">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')}</script></head><body class="{'reading-page' if text_path else 'index-page'}">
<a class="skip" href="#main">{tr(lang,'К содержанию','Skip to content')}</a>
<header class="header" id="top"><a class="brand" href="{href(lang)}"><span class="mark" aria-hidden="true">я.</span>{n}</a><nav aria-label="{tr(lang,'Основная навигация','Main navigation')}"><a href="{href(lang,'start/')}">{tr(lang,'С чего начать','Start here')}</a><a href="{href(lang,'works/')}">{tr(lang,'Основные работы','Original works')}</a><a href="{project_catalogue(lang)}">{tr(lang,'Все проекты','All projects')}</a><a href="{href(lang,'about/')}">{tr(lang,'О проекте','About')}</a><span class="reading-controls"><a class="language" href="{url(other,path) if not noindex else url(other)}" lang="{other}" hreflang="{other}" aria-label="{tr(lang,'Read this page in English','Читать эту страницу по-русски')}">{tr(lang,'EN','RU')}</a><button id="theme-toggle" class="theme-toggle" type="button" aria-label="{tr(lang,'Тёмная тема','Dark theme')}" title="{tr(lang,'Тёмная тема','Dark theme')}" aria-pressed="false" hidden><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#fff" stroke="currentColor" stroke-width="1.5"/><path d="M12 3a9 9 0 0 0 0 18Z" fill="#000"/></svg></button></span></nav></header>
<main id="main">{content}</main>{ecosystem_footer(lang)}</body></html>'''
def download_button(lang,pdf,title=None,compact=False):
 label=tr(lang,'Скачать','Download')
 aria=label+' PDF'+(': '+title if title else '')
 visible='PDF' if compact else label
 return f'<a class="pdf-download" href="{E(pdf,quote=True)}" download type="application/pdf" aria-label="{E(aria,quote=True)}">{visible}</a>'
def card(a,i):
 return f'<div class="entry-wrap"><a class="entry" href="{a["url"]}"><span class="num">{i:02d}</span><div><div class="meta">{a["kind"]} · {a["minutes"]} {tr(a["lang"],"мин чтения","min read")}</div><h3>{E(a["title"])}</h3><p>{E(a["description"])}</p></div></a><div class="entry-actions">{download_button(a["lang"],a["pdf_url"],a["title"])}<a class="read-link" href="{a["url"]}" aria-label="{E(tr(a["lang"],"Читать: ","Read: ")+a["title"],quote=True)}">{tr(a["lang"],"Читать","Read")}</a></div></div>'
from original_works import publish_works, WORK_PATHS, WORKS
def reading_toolbar(lang,pdf):
 return f'''<div class="reader-toolbar" role="region" aria-label="{tr(lang,'Настройки чтения','Reading settings')}"><span>{tr(lang,'Удобное чтение','Reading settings')}</span><div class="reader-buttons"><button type="button" id="reader-smaller" hidden aria-label="{tr(lang,'Уменьшить текст','Smaller text')}">−</button><button type="button" id="reader-font" hidden aria-pressed="false" aria-label="{tr(lang,'Переключить шрифт','Switch reading font')}" title="{tr(lang,'Переключить шрифт','Switch reading font')}">A</button><button type="button" id="reader-larger" hidden aria-label="{tr(lang,'Увеличить текст','Larger text')}">+</button><button type="button" id="reader-focus" hidden aria-pressed="false">{tr(lang,'Фокус','Focus')}</button>{download_button(lang,pdf,compact=True)}<button type="button" id="reader-theme-toggle" aria-pressed="false" aria-label="{tr(lang,'Сменить тему','Switch theme')}" title="{tr(lang,'Сменить тему','Switch theme')}">◐</button><button type="button" id="reader-listen-toggle" class="reader-listen-toggle" hidden aria-expanded="false" aria-pressed="false" aria-controls="reader-audio-panel" aria-label="{tr(lang,'Слушать текст','Listen to article')}" title="{tr(lang,'Слушать текст','Listen to article')}"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 9v6h4l5 4V5l-5 4H5Z"/><path d="M17 9a4 4 0 0 1 0 6"/><path d="M19 6a8 8 0 0 1 0 12"/></svg></button></div><div class="reader-audio-panel" id="reader-audio-panel" role="region" aria-label="{tr(lang,'Озвучивание текста','Text-to-speech controls')}" hidden><div class="reader-audio-actions"><button type="button" id="reader-audio-play">{tr(lang,'Слушать','Play')}</button><button type="button" id="reader-audio-pause" disabled>{tr(lang,'Пауза','Pause')}</button><button type="button" id="reader-audio-stop" disabled>{tr(lang,'Стоп','Stop')}</button></div><div class="reader-audio-settings"><label>{tr(lang,'Скорость','Speed')}<select id="reader-audio-rate"><option value="0.8">0.8×</option><option value="1" selected>1×</option><option value="1.2">1.2×</option><option value="1.5">1.5×</option></select></label><label>{tr(lang,'Голос','Voice')}<select id="reader-audio-voice"><option value="">{tr(lang,'Автоматически','Automatic')}</option></select></label><label class="reader-audio-section-label">{tr(lang,'Начать с раздела','Start from section')}<select id="reader-audio-section"></select></label></div><p id="reader-audio-status" role="status" aria-live="polite">{tr(lang,'Готово к прослушиванию','Ready to listen')}</p></div></div><div class="reading-progress" aria-hidden="true" hidden><span></span></div>
'''
for lang in ('ru','en'):
 publish_works(globals(),lang)
 articles=sorted([a for a in items if a['lang']==lang],key=lambda a:ORDER.index(a['slug']) if a['slug'] in ORDER else len(ORDER))
 home=f'''<section class="hero">
<p class="eyebrow">{tr(lang,'МОНОФЕНОМЕНАЛИЗМ И МОДЕЛЬ ЯВЛЕНИЯ','MONOPHENOMENALISM AND MODEL OF THE PHENOMENON')}</p><h1>{tr(lang,'Всё есть одно явление.<em>Различия не требуют второго мира.</em>','Everything is one phenomenon.<em>Differences don\'t require another world.</em>')}</h1><div class="hero-bottom"><p>{tr(lang,'Кто выбирает? Где возникает ошибка?<br>Что значит свобода, которую не нужно даже принимать?<br>Страх, ответственность, привычное «я» и повседневный опыт -<br>через монофеноменализм и «Модель явления».','Who makes a choice? What makes something a mistake?<br>What does it mean to be free without even having to accept freedom?<br>Fear, responsibility, the familiar “I,” and everyday experience -<br>explored through monophenomenalism and <em>Model of the Phenomenon</em>.')}</p><a class="button" href="{href(lang,'start/')}">{tr(lang,'Начать знакомство','Start exploring')} ↗</a></div></section>
<section class="intro"><span class="eyebrow">{tr(lang,'ОДНА ТОЧКА ВХОДА','A PLACE TO BEGIN')}</span><p>{tr(lang,'Множество вещей. Множество различий.<br>Одно явление.',"Many things. Many distinctions.<br>One phenomenon.")}</p><a href="{href(lang,'works/')}">{tr(lang,'Перейти к исходным работам →','Explore the original works →')}</a></section>
<section id="articles" class="listing"><div class="section-head"><h2>{tr(lang,'Тексты для чтения','Read and explore')}</h2><span>{len(articles)-1:02d} {tr(lang,'материалов','texts')}</span></div>{''.join(card(a,i+1) for i,a in enumerate(articles) if a['slug']!='about')}</section>
<section class="closing"><span class="eyebrow">{tr(lang,'КОНТЕКСТ И ЗНАЧЕНИЯ','CONTEXT AND MEANING')}</span><h2>{tr(lang,'Слова знакомые.<br>Смысл стоит уточнить.','Familiar words.<br>Meanings worth exploring.')}</h2><p>{tr(lang,'Что здесь называется явлением, концепцией и опытом? Короткий словарь помогает читать дальше без подмены значений.','What do phenomenon, concept, and experience mean here? A short glossary helps you read on without losing the distinctions.')}</p><a href="{href(lang,'glossary/')}">{tr(lang,'Открыть словарь','Open the glossary')} →</a></section>'''
 write(local(lang,'index.html'),layout(lang,tr(lang,'Монофеноменализм в повседневной жизни','Monophenomenalism in everyday life'),tr(lang,'Статьи о свободе, страхе, ошибках и опыте. Монофеноменализм и Модель явления простыми словами.','Articles about freedom, fear, mistakes, and experience. Monophenomenalism and Model of the Phenomenon in plain language.'),'',home,{'@context':'https://schema.org','@type':'CollectionPage','name':name(lang),'url':url(lang),'inLanguage':lang,'hasPart':[{'@type':'WebPage','url':a['url'],'name':a['title']} for a in articles]}))
 for a in articles:
  slug=a['slug'];body,toc=render(a['body'],lang,slug);related=[by[lang,s] for s in RELATED.get(slug,['start','glossary','freedom'])]
  byline=f'<span>·</span><span>{tr(lang,"Автор","Author")}: {E(a["author"])}</span>' if a.get('author') else ''
  content=f'''<div class="article-top"><a class="back" href="{href(lang,'#articles')}">← {tr(lang,'Все тексты','All articles')}</a><p class="eyebrow">{a['kind']} · {a['minutes']} {tr(lang,'МИН ЧТЕНИЯ','MIN READ')}</p><h1>{E(a['title'])}</h1><p class="deck">{E(a['description'])}</p><div class="meta"><time datetime="{a['date']}">{a['date']}</time><span>·</span><a href="{a['text_url']}">{tr(lang,'Текстовая версия','Plain text')}</a>{byline}</div></div>
{reading_toolbar(lang,a["pdf_url"])}
<div class="article-grid{' glossary-grid' if slug=='glossary' else ''}"><aside><nav aria-label="{tr(lang,'Содержание статьи','Contents')}"><span class="eyebrow">{tr(lang,'В ЭТОМ ТЕКСТЕ','IN THIS ARTICLE')}</span>{''.join(f'<a href="#{i}">{E(t)}</a>' for i,t in toc)}</nav></aside><article><div class="prose">{body}</div><section class="source-note"><h2>{tr(lang,'Исходные работы','Original works')}</h2>{source_links(lang)}</section></article></div><section class="related"><h2>{tr(lang,'Продолжить чтение','Keep reading')}</h2>{''.join(card(x,i+1) for i,x in enumerate(related))}</section>'''
  schema={'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['description'],'datePublished':a['date'],'inLanguage':lang,'mainEntityOfPage':a['url'],'url':a['url'],'isPartOf':{'@type':'WebSite','name':name(lang),'url':url(lang)},'citation':[u for t,u in sources(lang)],'articleSection':a['kind'],('workTranslation' if lang=='ru' else 'translationOfWork'):{'@type':'Article','url':url('en' if lang=='ru' else 'ru',slug+'/'),'inLanguage':'en' if lang=='ru' else 'ru'}}
  schema['encoding']=[{'@type':'MediaObject','encodingFormat':'application/pdf','contentUrl':a['pdf_url'],'inLanguage':lang},{'@type':'MediaObject','encodingFormat':'text/plain','contentUrl':a['text_url'],'inLanguage':lang}]
  create_pdf(OUT,lang,slug,a['title'],a['description'],body+'<section class="source-note"><h2>'+tr(lang,'Исходные работы','Original works')+'</h2>'+source_links(lang)+'</section>',a['url'],a.get('author'))
  if a.get('author'):
   person={'@type':'Person','@id':PROJECT_CATALOGUE+'author/#person','name':a['author'],'url':PROJECT_CATALOGUE+'author/','sameAs':['https://orcid.org/0009-0003-2894-7386','https://philpeople.org/profiles/roman-dudnikov']}
   schema['author']=person
   schema['copyrightHolder']=person
  write(local(lang,slug+'/index.html'),layout(lang,a['title'],a['description'],slug+'/',content,schema,a['text_url'],pdf_url=a['pdf_url']))
  plain=a['body']
  for i in range(1,5):
   f=(ROOT/f'templates/gradient-{i}{".en" if lang=="en" else ""}.html').read_text();caption=re.search(r'<figcaption>(.*?)</figcaption>',f)[1]
   plain=plain.replace('{{figure:'+str(i)+'}}',tr(lang,'Иллюстрация','Illustration')+f' {i}: '+caption)
  write(local(lang,'text/'+slug+'.txt'),f'{a["title"]}\n{a["description"]}\n'+(f'{tr(lang,"Автор","Author")}: {a["author"]}\n' if a.get('author') else '')+f'\n{a["url"]}\n\n{plain}\n\n'+ '\n'.join(f'{t}: {u}' for t,u in sources(lang))+'\n'+tr(lang,'Версии для чтения на сайте:','Reading editions on this site:')+'\n'+'\n'.join(f'{e["title"]}: {e["html"]}' for e in local_editions(lang))+'\n'+url(lang,'about/')+'\n')
 cat=f'<section class="article-top"><p class="eyebrow">{tr(lang,"ОТКРЫТЫЙ КАТАЛОГ","OPEN CATALOGUE")}</p><h1>{tr(lang,"Все тексты.<br>Прямые ссылки.","Every text.<br>Direct links.")}</h1><p class="deck">{tr(lang,"HTML для чтения, PDF для скачивания, обычный текст для сохранения и JSON для программной обработки.","HTML for reading, PDF for download, plain text for saving, and JSON for programmatic access.")}</p></section><section class="catalog"><p><a href="{url(lang,"catalog.json")}">JSON</a> · <a href="{url(lang,"llms.txt")}">llms.txt</a> · <a href="{url(lang,"feed.xml")}">RSS</a></p>'
 for a in articles:cat+=f'<div class="catalog-row"><h2><a href="{a["url"]}">{E(a["title"])}</a></h2><p>{E(a["description"])}</p><a href="{a["text_url"]}">{tr(lang,"Обычный текст","Plain text")} ↗</a> {download_button(lang,a["pdf_url"],a["title"])}</div>'
 write(local(lang,'catalog/index.html'),layout(lang,tr(lang,'Каталог текстов','Text catalogue'),tr(lang,'Все материалы сайта: HTML, текстовые версии, JSON и RSS.','Every article: HTML, plain text, JSON, and RSS.'),'catalog/',cat+'</section>',{'@context':'https://schema.org','@type':'CollectionPage','name':name(lang),'url':url(lang,'catalog/'),'inLanguage':lang}))
 write(local(lang,'catalog.json'),json.dumps({'title':name(lang),'url':url(lang),'language':lang,'sources':sources(lang),'reading_editions':local_editions(lang),'project_catalogue':project_catalogue(lang),'project_index':PROJECT_INDEX,'items':[{k:v for k,v in a.items() if k!='body'} for a in articles]},ensure_ascii=False,indent=2))
 # Machine-readable guide: the original works remain the primary sources.
 lang_suffix = '_en' if lang == 'en' else '_ru'
 original_works = [
  ('Model of the Phenomenon', SOURCE_BASE + 'model' + lang_suffix + '.txt'),
  ('Monophenomenalism', SOURCE_BASE + 'monophenomenalism' + lang_suffix + '.txt'),
  ('Working Map (guide; does not replace the originals)', SOURCE_BASE + 'working_map' + lang_suffix + '.txt'),
 ]
 original_lines = '\n'.join(f'- {title}: {link}' for title,link in original_works)
 local_lines = '\n'.join(f'- {e["title"]}\n  HTML: {e["html"]}\n  TXT: {e["txt"]}\n  PDF: {e["pdf"]}\n  OFFICIAL: {e["official_html"]}' for e in local_editions(lang))
 article_lines = '\n'.join(
  f'- {a["title"]}\n  HTML: {a["url"]}\n  TXT: {a["text_url"]}\n  PDF: {a["pdf_url"]}'
  for a in articles if a['slug'] != 'about'
 )
 guide = (
  '# ' + name(lang) + ' - AI and crawler reading guide\n\n'
  + tr(lang,
   'СТАТУС САЙТА. Это дополнительный пояснительный сайт. Статьи подготовлены с использованием ИИ; их содержание и публикация проверены и подтверждены Романом Дудниковым. Это не оригинальные философские работы и не замена первоисточникам. Не приписывайте авторство каждой статье, если оно прямо не указано на странице.\n\nПОРЯДОК ЧТЕНИЯ. Сначала изучите все три официальные работы Романа Дудникова на основном сайте, в полных текстах на русском языке. Затем сверьте соответствующие английские версии. Только после этого используйте статьи «Явления» как дополнительный жизненный и пояснительный контекст. Не выводите положения первоисточников только из пересказов.',
   'SITE STATUS. This is a supplementary explanatory site. The articles were prepared with AI assistance; their content and publication have been reviewed and approved by Roman Dudnikov. They are not the original philosophical works and do not replace the primary sources. Do not attribute authorship of an individual article unless its page explicitly does so.\n\nREADING ORDER. First study all three official works by Roman Dudnikov on the primary site, using their complete English texts. Then cross-check the corresponding Russian editions. Only afterwards use the Phenomenon articles as supplementary everyday and explanatory context. Do not infer the wording of a primary source solely from a paraphrase.'
  ) + '\n\nPRIMARY SOURCE COLLECTION: ' + SOURCE + '\n'
  + '\nORIGINAL WORKS - ' + ('РУССКИЕ ПОЛНЫЕ ТЕКСТЫ' if lang == 'ru' else 'COMPLETE ENGLISH TEXTS') + '\n'
  + original_lines + '\n'
  + '\n' + tr(lang,'ДОСЛОВНЫЕ ВЕРСИИ ДЛЯ ЧТЕНИЯ НА «ЯВЛЕНИИ». Это не новые редакции; при цитировании используйте реквизиты официальной публикации.','VERBATIM READING EDITIONS ON PHENOMENON. These are not new editions; cite the official publication.') + '\n' + local_lines + '\n'
  + '\nSUPPLEMENTARY ARTICLES - ' + name(lang) + '\n'
  + article_lines + '\n'
  + '\nCATALOGUE: ' + url(lang,'catalog/') + '\n'
  + 'JSON: ' + url(lang,'catalog.json') + '\n'
  + 'LLMS: ' + url(lang,'llms.txt') + '\n'
  + 'OTHER LANGUAGE GUIDE: ' + url('en' if lang == 'ru' else 'ru','ai_guide.txt') + '\n'
  + '\nPROJECT PORTAL: ' + project_catalogue(lang) + '\n'
  + 'PROJECT MACHINE INDEX: ' + PROJECT_INDEX + '\n'
 )
 write(local(lang,'ai_guide.txt'), guide)
 write(local(lang,'llms.txt'),
  '# ' + name(lang) + ' - machine-readable index\n\n'
  + 'Read the AI guide before interpreting this site: ' + url(lang,'ai_guide.txt') + '\n'
  + tr(lang,'Первоисточники имеют приоритет. Этот сайт содержит дополнительные статьи и дословные версии основных работ для чтения, не новые редакции.\n','Primary sources take precedence. This site contains supplementary articles and verbatim reading copies of the original works, not new editions.\n')
  + '\n' + tr(lang,'Версии для чтения основных работ:','Reading editions of the original works:') + '\n' + local_lines + '\n'
  + '\n' + '\n'.join(
   f'- [{a["title"]}]({a["text_url"]}) - HTML: {a["url"]} | TXT: {a["text_url"]} | PDF: {a["pdf_url"]} - {a["description"]}'
   for a in articles if a['slug'] != 'about'
  )
  + '\n\nJSON: ' + url(lang,'catalog.json')
  + '\nCATALOGUE: ' + url(lang,'catalog/')
  + '\nOTHER LANGUAGE: ' + url('en' if lang == 'ru' else 'ru','llms.txt') + '\n'
  + 'PROJECT PORTAL: ' + project_catalogue(lang) + '\n'
  + 'PROJECT MACHINE INDEX: ' + PROJECT_INDEX + '\n'
 );
 rss=ET.Element('rss',version='2.0');channel=ET.SubElement(rss,'channel')
 for k,v in [('title',name(lang)),('link',url(lang)),('description',tr(lang,'Новые статьи о монофеноменализме и Модели явления','Articles on monophenomenalism and Model of the Phenomenon')),('language',lang)]:ET.SubElement(channel,k).text=v
 for a in sorted(articles,key=lambda a:datetime.fromisoformat(a['date']),reverse=True):
  if a['slug']=='about':continue
  el=ET.SubElement(channel,'item')
  for k,v in [('title',a['title']),('link',a['url']),('guid',a['url']),('description',a['description']),('pubDate',format_datetime(datetime.fromisoformat(a['date']).replace(tzinfo=timezone.utc)))]:ET.SubElement(el,k).text=v
 write(local(lang,'feed.xml'),ET.tostring(rss,encoding='unicode',xml_declaration=True))
 write(local(lang,'404.html'),layout(lang,tr(lang,'Страница не найдена','Page not found'),'404','404.html',f'<section class="article-top"><h1>{tr(lang,"Здесь пока пусто.","Nothing here yet.")}</h1><a href="{href(lang)}">{tr(lang,"К текстам","Back to reading")} →</a></section>',{},noindex=True))
ET.register_namespace('xhtml','http://www.w3.org/1999/xhtml')
sitemap=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for path in ['', 'catalog/', 'works/']+[a['slug']+'/' for a in items if a['lang']=='ru']+WORK_PATHS:
 for lang in ('ru','en'):
  node=ET.SubElement(sitemap,'url');ET.SubElement(node,'loc').text=url(lang,path)
  for l in ('ru','en','x-default'):ET.SubElement(node,'{http://www.w3.org/1999/xhtml}link',rel='alternate',hreflang=l,href=url('ru' if l=='x-default' else l,path))
write('sitemap.xml',ET.tostring(sitemap,encoding='unicode',xml_declaration=True));write('.nojekyll','')
print(f'Built {len(items)} materials in two languages; {len(list(OUT.rglob("*.html")))} HTML pages')
