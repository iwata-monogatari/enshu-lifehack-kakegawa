"""Generate dated notices from a single list. Keep existing deep links stable."""
from html import escape as esc

def attrs(row, hide=False):
    if not row.get('until'):
        return ''
    return ' data-until="'+row['until']+'"' + (' data-hide-expired' if hide else '')

def anchor(href, title):
    return '<a href="'+esc(href,quote=True)+'">'+esc(title)+'</a>'

def home_news(rows):
    parts=[]
    for row in rows:
        if not row.get('home'):
            continue
        url = row.get('detail') or row['source']
        parts.append(
          '<article'+attrs(row,True)+'><p class="date-line">'+esc(row['period'])+'</p>'
          '<h3>'+anchor(url,row['title'])+'</h3><p>'+esc(row.get('short', row['summary']))+'</p>'
          '<p class="mini">'+anchor(row['source'],row.get('sourceLabel','掛川市の公式案内'))+'</p></article>')
    return ('<section class="refresh-section" id="home-news"><div class="section-heading"><div>'
            '<p class="eyebrow">2026年12月12日 更新</p><h2>暮らしの締切とお知らせ</h2></div>'
            '<a href="/guide/updates/">お知らせ一覧へ →</a></div><div class="news-grid">'+''.join(parts)+'</div>'
            '<p data-no-news hidden>新しい日程は<a href="https://www.city.kakegawa.shizuoka.jp/">掛川市の公式サイト</a>でご確認ください。</p>'
            '<p class="mini">申込みやお出かけの前に、各案内の公式ページをご確認ください。</p></section>')

def section(row):
    follow = ' ／ '+anchor(row['detail'],row['label']) if row.get('detail') else ''
    return ('<section class="guide-section"'+attrs(row)+'><h2 id="'+row['id']+'">'+esc(row['title'])+'</h2>'
            '<p class="date-line">'+esc(row['period'])+' <span class="badge" data-expiry-label="'+esc(row.get('closed','掲載期間終了'))+'">'+esc(row['status'])+'</span></p>'
            '<p>'+esc(row['summary'])+'</p><p class="source-links">'+anchor(row['source'],row.get('sourceLabel','掛川市の公式案内'))+follow+'</p></section>')

def updates_body(rows):
    return ''.join(section(row) for row in rows)

def toc(body):
    import re
    links = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>',body)
    return '<nav class="guide-toc" aria-label="このページの目次"><b>このページでわかること</b><ol>'+''.join('<li>'+anchor('#'+i,h)+'</li>' for i,h in links)+'</ol></nav>'
