"""Build authored guides + marked home sections, preserving existing articles/links.
Sources: data/refresh-guides.json, refresh-news.json, place-directory.json.
Run before inject_parts, build-search-index and build_sitemap. No network needed.
"""
import json,re,html
from datetime import date
from notices import home_news, updates_body, toc
from generate_pages import load_content_map, quick_answer_html
from pathlib import Path
from local_articles import build_local_articles, load_articles, update_guide_body
ROOT=Path(__file__).resolve().parent.parent
SITE='https://kakegawa.enshu-lifehack.com'
guides=json.loads((ROOT/'data/refresh-guides.json').read_text(encoding='utf8'))
news=json.loads((ROOT/'data/refresh-news.json').read_text(encoding='utf8'))
priority_life_pages={
 '/life/troubles-consult/living-costs-trouble/',
 '/life/education/school-zones/',
 '/life/education/after-school-club/',
 '/life/start-living/water-start-stop-fees/',
 '/life/start-living/garbage-sorting-calendar/',
 '/life/start-living/certificates/',
 '/life/housing/municipal-housing/',
 '/life/play-out/visit-library/',
 '/life/living-soon/transportation/',
}
articles=load_articles()
build_local_articles(articles)
esc=html.escape
notice_guides={'1215418':('/guide/water-bill-relief/','減免額と請求額の見方')}
def link(u,t):return '<a href="'+esc(u,quote=True)+'">'+esc(t)+'</a>'
def date_label(value):
 day=date.fromisoformat(value)
 return f"{day.year}年{day.month}月{day.day}日"

def checked_time(value):
 return f'<time datetime="{value}">{date_label(value)}</time>'

def card(g):return '<a class="guide-card" href="'+g['href']+'"><span class="guide-icon" aria-hidden="true">'+g['icon']+'</span><h3>'+esc(g['title'].split('｜')[0])+'</h3><p>'+esc(g['lead'])+'</p><span class="card-arrow" aria-hidden="true">→</span></a>'
nav='<nav class="guide-nav" aria-label="主なガイド"><div class="wrap">'+link('/#category-links','手続き')+link('/guide/updates/','最新情報')+link('/guide/visit/','お出かけ')+link('/guide/food/','お茶・特産品')+link('/guide/urgent/','急病のとき')+'</div></nav>'
(ROOT/'parts/header.html').write_text('<header class="site"><div class="wrap"><a class="logo" href="/">掛川ライフハック</a><span class="tag">暮らす・訪ねる・困りごとを解決する</span></div></header>'+nav,encoding='utf8')
(ROOT/'parts/head-css.html').write_text('<link rel="stylesheet" href="/assets/site.css?v=20261119b"><link rel="stylesheet" href="/assets/refresh.css?v=20261119c">',encoding='utf8')
for g in guides:
 related=[x for x in guides if x['href']!=g['href'] and x['href'] in ['/guide/moving/','/guide/parenting/','/guide/visit/','/guide/updates/']]
 page='''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>'''+esc(g['title'])+''' | 掛川ライフハック</title><meta name="description" content="'''+esc(g['lead'],quote=True)+'''">
<link rel="canonical" href="'''+SITE+g['href']+'''"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<!-- PART:head-css:START --><!-- PART:head-css:END --></head><body class="hub guide-page">
<!-- PART:header:START --><!-- PART:header:END -->
<main class="wrap"><p class="breadcrumb">'''+link('/','ホーム')+''' / 実用ガイド</p>
<header class="guide-hero"><p class="eyebrow"><span aria-hidden="true">'''+g['icon']+'''</span> 掛川の実用ガイド</p><h1>'''+esc(g['title'])+'''</h1><p class="lead">'''+esc(g['lead'])+'''</p><p class="date-line">公式情報確認：'''+checked_time(g.get('checked','2026-11-19'))+'''</p></header>
<p class="editorial-note">掛川市の公式サイトではありません。個別の申請条件・営業日・受付状況は、各項目の公式リンクで確認してください。</p>'''
 body=update_guide_body(g, articles)
 if g['href'] == '/guide/updates/':
  body=updates_body(news[:4])+g.get('seasonal','')+updates_body(news[4:])+body
  page=page.replace('公式情報確認：','主な日程の更新：')
 if 'data-until' in body:
  page=page.replace('</head>', '<script defer src="/assets/notice-status.js?v=20261212"></script></head>', 1)
 local_guide=g['href'] in ('/guide/visit/', '/guide/food/')
 if local_guide:
  page=page.replace('</head>', '<link rel="stylesheet" href="/assets/local-articles.css?v=1"></head>', 1)
 headings=re.findall(r'<h2>(.*?)</h2>',body)
 for i,h in enumerate(headings):body=body.replace('<h2>'+h+'</h2>','<h2 id="section-'+str(i+1)+'">'+h+'</h2>',1)
 if g['href']=='/guide/updates/':page+=toc(body)+body
 else:page+='<nav class="guide-toc" aria-label="このページの目次"><b>このページでわかること</b><ol>'+''.join('<li>'+link('#section-'+str(i+1),h)+'</li>' for i,h in enumerate(headings))+'</ol></nav>'+body
 page+='<section class="guide-section"><h2>ほかのガイドへ</h2><div class="guide-grid">'+''.join(card(x) for x in related)+'</div></section>'
 if g['href'] != '/guide/visit/':
  page+='<p class="check-storage">チェック機能はこの端末のブラウザーにのみ保存されます。個人情報の送信や手続きの申請は行いません。共有端末では使い終わったらチェックを解除してください。</p>'
 script_version='?v=2' if local_guide else ''
 page+=f'</main><script src="/assets/guide-tools.js{script_version}" defer></script><!-- PART:footer:START --><!-- PART:footer:END --></body></html>'
 f=ROOT/g['href'].strip('/')/'index.html';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(page,encoding='utf8')

home=ROOT/'index.html';s=home.read_text(encoding='utf8')
home_title = '掛川ライフハック｜暮らし・子育て・手続き・観光の地域ガイド'
home_description = '掛川市の暮らし・子育て・介護・引っ越しと、お茶・城下町・大東・大須賀のお出かけを案内。公式情報の変更、受付状況、チェックリスト、地区別の相談先を整理する非公式ガイドです。'
hero_image_path = '/assets/discover-photos/castle-960.webp'
s=re.sub(r'<title>.*?</title>',f'<title>{esc(home_title)}</title>',s,count=1)
s=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{esc(home_description,quote=True)}">',s,count=1)
quick='<section id="quick-start" class="refresh-section"><h2>困りごとから探す</h2><div class="quick-grid">'+''.join('<a href="'+guides[i]['href']+'"><span aria-hidden="true">'+guides[i]['icon']+'</span><strong>'+label+'</strong><small>'+desc+'</small></a>' for i,label,desc in [(0,'引っ越し・移住','水道・住所変更・地区選び'),(1,'子育て・入園','手当・医療費・園の申請'),(4,'親の介護','地区別の相談先・認定'),(3,'ごみ・片付け','区域別カレンダー・リユース'),(7,'市役所・証明書','窓口時間・コンビニ交付'),(5,'住まい・空き家','市営住宅・実家の売却・解体'),(8,'防災・避難','住所のリスクと家族の準備'),(6,'おくやみ','予約・持ち物・相続'),(2,'急病・けが','救急相談と診療時間')])+'</div></section>'
block='<!-- REFRESH:START -->'+quick+home_news(news)+'<!-- REFRESH:END -->'
s=re.sub(r'<!-- REFRESH:START -->.*?<!-- REFRESH:END -->',lambda _:block,s,count=1,flags=re.S)
# The calendar, gallery, weekend widget and editorial FAQ are maintained separately.
home_share_fields = {
 'og:type': 'website',
 'og:locale': 'ja_JP',
 'og:site_name': '掛川ライフハック',
 'og:url': SITE+'/',
 'og:title': home_title,
 'og:description': home_description,
 'og:image': SITE+hero_image_path,
 'og:image:width': '960',
 'og:image:height': '640',
 'og:image:alt': '掛川城の木造復元天守',
}
home_share='<meta name="robots" content="max-image-preview:large">'+''.join(
 f'<meta property="{key}" content="{esc(value,quote=True)}">' for key,value in home_share_fields.items()
)+'<meta name="twitter:card" content="summary_large_image">'
share_block='<!-- HOME-SHARE:START -->'+home_share+'<!-- HOME-SHARE:END -->'
if '<!-- HOME-SHARE:START -->' in s:
 s=re.sub(r'<!-- HOME-SHARE:START -->.*?<!-- HOME-SHARE:END -->',lambda _:share_block,s,count=1,flags=re.S)
else:
 s=s.replace('</head>',share_block+'\n</head>',1)
home.write_text(s,encoding='utf8')
# Apply separately dated source notes without replacing manual article additions.
for note in json.loads((ROOT/'data/current-notes.json').read_text(encoding='utf8')):
 f=ROOT/note['href'].strip('/')/'index.html'
 s=f.read_text(encoding='utf8')
 extra=' ／ '+link(note['extra_source'],'水道基本料金の減免') if 'extra_source' in note else ''
 if note.get('extra_source') == 'https://www.city.kakegawa.shizuoka.jp/gyosei/docs/1215418.html':
  extra+=' ／ '+link(*notice_guides['1215418'])
 if note['href'] == '/life/education/after-school-club/':
  extra+=' ／ '+link('https://www.city.kakegawa.shizuoka.jp/gyosei/docs/919599.html','2027年度の入所申込書類')
 block='<!-- CURRENT:START --><aside class="verified-update"><h2>'+date_label(note['date'])+'確認の変更・補足</h2><p>'+esc(note['text'])+'</p><p>'+link(note['source'],'公式案内で確認する')+extra+' ／ '+link('/guide/'+note['guide']+'/','手順と準備をまとめて見る')+'</p></aside><!-- CURRENT:END -->'
 if note.get('until'):
  block=block.replace('<aside class="verified-update">','<aside class="verified-update" data-until="'+note['until']+'" data-hide-expired>')
  if 'notice-status.js' not in s:
   s=s.replace('</head>', '<script defer src="/assets/notice-status.js?v=20261212"></script></head>',1)
 for tel in ('053-455-0025','0537-21-1715','0537-21-1209'):
  block=block.replace('（'+tel+'）','（'+link('tel:'+tel.replace('-',''),tel)+'）')
 if '<!-- CURRENT:START -->' in s:s=re.sub(r'<!-- CURRENT:START -->.*?<!-- CURRENT:END -->',lambda _:block,s,flags=re.S)
 else:
  pos=s.find('</section>',s.find('<section class="hero"'))+len('</section>')
  if pos<len('</section>'):raise RuntimeError(str(f))
  s=s[:pos]+block+s[pos:]
 f.write_text(s,encoding='utf8')
# Update static life-page excerpts from the corresponding on-page introduction.
content_by_path=load_content_map()
for topic in json.loads((ROOT/'data/topics_master.json').read_text(encoding='utf8')):
 f=ROOT/topic['href'].strip('/')/'index.html'
 s=f.read_text(encoding='utf8')
 intro=re.search(r'<p class="lead">([^<]+)</p>',s)
 if intro is None:
  raise ValueError(f'Missing life-page introduction: {f}')
 lead=html.unescape(intro[1]).strip()
 description=lead if '掛川' in lead else '掛川市の案内。'+lead
 s=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m[1]+esc(description,quote=True)+m[2],s,count=1)
 title=topic['title']
 title_html=esc(title)
 if topic['href'] in priority_life_pages:
  s=re.sub(r'<title>[^<]+</title>',lambda _:f'<title>{title_html} | 掛川ライフハック</title>',s,count=1)
  s=re.sub(r'(<h1[^>]*>)[^<]+(</h1>)',lambda m:m[1]+title_html+m[2],s,count=1)
 answer=content_by_path.get(topic['href'],{}).get('quick_answer')
 if answer:
  answer_block=quick_answer_html(answer)
  if '<!-- SEARCH-INTENT:START -->' in s:
   s=re.sub(r'<!-- SEARCH-INTENT:START -->.*?<!-- SEARCH-INTENT:END -->',lambda _:answer_block,s,count=1,flags=re.S)
  else:
   hero_end=s.index('</section>',s.index('<section class="hero"'))+len('</section>')
   s=s[:hero_end]+answer_block+s[hero_end:]
 f.write_text(s,encoding='utf8')
print('Built',len(guides),'guides and home marked sections')
