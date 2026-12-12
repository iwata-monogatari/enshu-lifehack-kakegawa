"""Shared article controls for the published /life/ pages. Safe to re-run."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]
TOOLS = '<link rel="stylesheet" href="/assets/life-tools.css?v=20261212"><script defer src="/assets/life-tools.js?v=20261212"></script>'
SHORTCUTS = '<nav class="life-shortcuts" aria-label="別の案内を探す"><a href="/#site-search-input">サイト内検索</a><a href="/kurashi-calendar/">暮らしカレンダー</a><a href="/#category-links">手続き一覧</a></nav>'
BADGES = {
    'kakegawa-lb.jp':'かけがわランド・バンク',
    'library.city.kakegawa.shizuoka.jp':'掛川市立図書館',
    'yoyacool.e-harp.jp':'予約サービス',
    'www.kakegawa-edu.net':'施設案内',
    'kakegawa-shisetsu.com':'施設案内',
    'kakegawa-life.com':'移住情報',
}
ADVICE = {
    'housing/vacant-house':'空き家を管理するか、貸すか、売るか',
    'housing/clean-parents-house':'実家を片付ける前に、残すものを整理',
    'housing/sell-house':'売り出す前に、費用と価格の目安を知る',
    'end-of-life/house-became-vacant':'空き家になった実家を、まずどうするか',
    'end-of-life/inherited-house':'相続した家を残すか、売るか',
    'end-of-life/inherited-vacant-house':'相続した空き家の管理と売却を比較する',
    'troubles-consult/vacant-house-consultation':'ご家族で実家の今後を相談したいとき',
}
# Do not show a commercial prompt on public housing, crisis or health pages.
def advice(slug):
    src = slug.split('/')[-1]
    return (
        '<aside class="home-advice" aria-label="運営会社の不動産相談">'
        '<h2>'+escape(ADVICE[slug])+'</h2>'
        '<p>掛川市の実家について、今の状態での価格の目安や、片付け・修繕をどこまで進めるかを「実家カルテ」で整理できます。売却を決める前でもご相談いただけます。</p>'
        '<p class="mini">運営会社の富士ヶ丘サービス株式会社が提供する民間の無料相談です。申込みだけで売却の依頼にはなりません。</p>'
        '<a class="karte" data-track-click="fudosan_transition" href="https://fudosan.atawi.link/?utm_source=kakegawa_lifehack&amp;utm_medium=referral&amp;utm_campaign=city_support&amp;utm_content='+src+'#apply">無料の実家カルテを申し込む</a>'
        '<a href="tel:0538313308" data-track-click="home_fujigaoka_property_phone">電話で相談する 0538-31-3308</a></aside>'
    )

def badge(m):
    site = urlsplit(m[2]).hostname
    return m[1]+BADGES.get(site,'掛川市公式' if site=='www.city.kakegawa.shizuoka.jp' else '外部サイト')+'</span>'

def finish(page, slug):
    page = re.sub(r'(<!-- PART:footer:END -->)\s*<script defer src="https://fujigaoka-analytics-worker\.hiroyukio0122\.workers\.dev/tracker\.js" data-site="kakegawa-lifehack" data-fujigaoka-analytics="true"></script>',r'\1',page)
    if '/assets/life-tools.css' not in page:
        page = page.replace('<!-- PART:head-css:END -->','<!-- PART:head-css:END -->'+TOOLS,1)
    if 'class="life-shortcuts"' not in page:
        page = page.replace('<section class="hero">',SHORTCUTS+'<section class="hero">',1)
    page = re.sub(r'(<a [^<>]*href="(https?://[^"]+)"[^<>]*>[^<>]*<span>)掛川市公式</span>',badge,page)
    page = page.replace('<section class="type-panel" id=', '<section class="type-panel" tabindex="-1" id=')
    page = page.replace('タイプ別・最初の一歩','状況に合わせて手順を確認')
    page = page.replace('あてはまるタイプを選ぶと、先に確認することと動けるリンクが表示されます。','近い状況を選ぶと、確認することと相談先が表示されます。')
    page = page.replace('不安を先につぶすQ&amp;A','よくある質問')
    page = page.replace('<section class="feedback-box" id="feedback">','<section class="feedback-box" id="feedback" hidden>')
    page = re.sub(r'data-feedback="(solved|still_worried|could_not_find)"(?! data-track-click)',r'data-feedback="\1" data-track-click="life_feedback_\1"',page)
    page = page.replace('<p class="fb-thanks">','<p class="fb-thanks" role="status" tabindex="-1">')
    page = page.replace('いただいた反応は、ページ改善のためだけに使います。お名前や連絡先は取得しません。','選んだ回答を案内の改善に役立てます。お名前や連絡先の入力は不要です。')
    # Decorative heading and breadcrumb icons must not be announced as text.
    page = re.sub(r'(<h3>| ／ (?:<a href="[^"]+">)?)([^\s<>]+)(?= )',lambda m:m[1]+('<span aria-hidden="true">'+m[2]+'</span>' if any(ord(c)>0xffff or 0x2300<=ord(c)<=0x2bff for c in m[2]) else m[2]),page)
    if slug in ADVICE and 'class="home-advice"' not in page:
        # Existing care links remain available after the relevant real-estate contact.
        target='<div class="company-strip">' if '<div class="company-strip">' in page else '<section class="feedback-box"'
        page=page.replace(target,advice(slug)+target,1)
    return page

def main():
    for f in (ROOT/'life').rglob('index.html'):
        raw=f.read_bytes()
        h=finish(raw.decode(),f.parent.relative_to(ROOT/'life').as_posix())
        if h.encode()!=raw:
            f.write_bytes(h.encode())

if __name__=='__main__':
    main()
