#!/usr/bin/env python3
"""Static builder for the Valerie Zatt proof site (Neural Rank Labs).
Reads src/content.json and writes plain HTML pages to the repo root.
Proof only: every page is noindex, robots.txt disallows all, no canonical tags."""
import json, os, re, html, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get('BASE', '/valerie-zatt-clone-proof')
C = json.load(open(os.path.join(ROOT, 'src', 'content.json')))
PAGES = {p['path']: p for p in C['pages']}
E = html.escape
PHONE = '(858) 882-7932'; TEL = 'tel:(858) 882-7932'; EMAIL = 'valeriezatt@gmail.com'
LOGO_LIGHT = '/assets/img/d1ecfcf1-599a.png'
LOGO_DARK = '/assets/img/5b9893f4-794e.png'

def u(path):
    """Internal URL with the Pages prefix. Keeps live paths."""
    if not path: return BASE + '/contact/'
    if path.startswith(('http', 'mailto:', 'tel:', '#')): return path
    if path.startswith('/assets/'): return BASE + path
    frag = ''
    if '#' in path: path, frag = path.split('#', 1); frag = '#' + frag
    q = ''
    if '?' in path: path = path.split('?', 1)[0]
    if path.startswith('/home-search'): path = '/home-search/listings'
    if path in ('', '/'): return BASE + '/' + frag
    return BASE + path.rstrip('/') + '/' + frag

def fix_html(h):
    h = re.sub(r'\{\{img:([^}]+)\}\}', lambda m: u(m.group(1)), h)
    h = re.sub(r'href="(/[^"]*)"', lambda m: f'href="{u(m.group(1))}"', h)
    h = re.sub(r'href="tel:\s*', 'href="tel:', h)
    return h

def img(src, alt='', cls='', eager=False):
    if not src: return ''
    return f'<img src="{u(src)}" alt="{E(alt or "")}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} loading="{"eager" if eager else "lazy"}" decoding="async">'

def btn(text, href, style='dark', line=True):
    return f'<a class="btn btn--{style}" href="{u(href)}"><span>{E(text)}</span>{"<i class=\"btn__line\" aria-hidden=\"true\"></i>" if line else ""}</a>'

def bgstyle(s, default_overlay='rgba(0,0,0,.4)'):
    css = s.get('css', {})
    bgimg = s.get('bgimg') or css.get('bgurl')
    ov = css.get('overlay', default_overlay)
    bg = css.get('bgcolor') or ('#000' if s.get('bg') == 'dark' else '#fff')
    if s.get('bg') == 'dark' and bg.lower() in ('#fff', '#ffffff') and not bgimg: bg = '#000'
    col = css.get('color') or ('#fff' if s.get('font') == 'light' else '#000')
    if bg.lower() in ('#fff', '#ffffff', '#f1f1f1') and not bgimg and col.lower() in ('#fff', '#ffffff', '#c0c0c0'): col = '#000'
    if bgimg:
        return f' style="color:{col};background-color:{bg};background-image:linear-gradient({ov},{ov}),url({u(bgimg)})"'
    return f' style="color:{col};background-color:{bg}"'
    if bgimg:
        return f' style="background-color:{bg};background-image:linear-gradient({ov},{ov}),url({u(bgimg)})"'
    return f' style="background-color:{bg}"'

SOCIAL_ICONS = {
 'linkedin': '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.7-2 4 0 4.7 2.6 4.7 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/>',
 'zillow': '<path d="M12 3 3 10v11h6v-6h6v6h6V10z"/>',
 'facebook': '<path d="M14 8V6.5c0-.8.2-1.3 1.4-1.3H17V2.2C16.7 2.1 15.6 2 14.4 2 11.9 2 10.2 3.5 10.2 6.3V8H7.5v3.3h2.7V22H14V11.3h2.8l.4-3.3z"/>',
 'compass': '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
 'instagram': '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.5" cy="6.5" r="1.2"/>',
 'yelp': '<path d="M10 2v10L5 4.5C6.5 3 8 2.3 10 2zm2 12 6 2-1 3.5zm-1.5 0L9 20H5.5zm1-3 6-3 .5 4zM5 7l5 5-6 1z"/>',
}
def social_key(h):
    for k in SOCIAL_ICONS:
        if k in h: return k
    return 'compass'
def socials(links, cls='socials'):
    items = ''.join(f'<li><a href="{h}" target="_blank" rel="noopener" aria-label="{'Brokerage' if social_key(h) == 'compass' else social_key(h).title()}"><svg viewBox="0 0 24 24" aria-hidden="true">{SOCIAL_ICONS[social_key(h)]}</svg></a></li>' for h in links)
    return f'<ul class="{cls}">{items}</ul>'
SOCIALS = ['https://www.facebook.com/coastalrealestatebroker/', 'https://www.instagram.com/valerie.zatt/', 'https://www.linkedin.com/in/valerie-zatt-7471a41a/', 'https://www.yelp.com/biz/valerie-zatt-sothebys-international-realty-san-diego', 'https://www.zillow.com/profile/vmarrone3', 'https://www.compass.com/agents/valerie-zatt/']

NAV = [('Portfolio', '/properties'), ('Neighborhoods', '/neighborhoods'), ('Search Homes', '/home-search/listings'), ('Home Valuation', '/home-valuation'), ("Let's Connect", '/contact')]
SIDE = [[('Home', '/'), ('About Valerie', '/about'), ('Portfolio', '/properties')],
        [('Home Search', '/home-search/listings'), ('Home Valuation', '/home-valuation'), ('Neighborhoods', '/neighborhoods')],
        [('Testimonials', '/testimonials'), ('Blog', '/blog'), ("Let's Connect", '/contact')],
        [('Compass Concierge', '/compass-concierge'), ('My Search Portal', '/home-search/listings')]]

def header():
    nav = ''.join((f'<li><a role="button" data-goto="{u(h)}" tabindex="0">{E(t)}</a></li>' if h == '/contact' else f'<li><a href="{u(h)}">{E(t)}</a></li>') for t, h in NAV)
    side = ''.join('<ul>' + ''.join(f'<li><a href="{u(h)}">{E(t)}</a></li>' for t, h in g) + '</ul>' for g in SIDE)
    return f'''<header class="site-header" id="top">
  <div class="site-header__in">
    <a class="site-header__logo" href="{u('/')}"><img src="{u(LOGO_LIGHT)}" alt="Compass" width="190" height="24"></a>
    <nav class="site-nav" aria-label="Main"><ul>{nav}</ul></nav>
    <div class="site-header__actions">
      <a class="pill pill--outline pill--contact" href="tel:8588827932" data-phone="{PHONE}">Contact Us</a>
      <button class="burger" type="button" aria-label="Open menu" aria-controls="sidemenu" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="sidemenu" id="sidemenu" aria-hidden="true">
  <button class="sidemenu__close" type="button" aria-label="Close menu">&times;</button>
  <div class="sidemenu__in">
    <nav class="sidemenu__nav" aria-label="Site menu">{side}</nav>
    <div class="sidemenu__foot">
      <div><p class="label">Contact</p><p>VALERIE ZATT | CA DRE# 01444780</p><p><a href="{TEL}">{PHONE}</a></p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
      <div><p class="label">Office</p><p>7863 Girard Avenue #210<br>La Jolla, CA 92037</p></div>
      <div><p class="label">Follow Me</p>{socials(SOCIALS, 'socials socials--light')}</div>
    </div>
  </div>
</div>'''

EHO_SVG = '''<svg class="eho" viewBox="0 0 64 64" role="img" aria-label="Equal Housing Opportunity"><path d="M32 6 4 26h7v30h42V26h7z" fill="none" stroke="currentColor" stroke-width="4"/><rect x="20" y="31" width="24" height="5"/><rect x="20" y="41" width="24" height="5"/></svg>'''
REALTOR_SVG = '''<svg class="realtor" viewBox="0 0 64 64" role="img" aria-label="REALTOR"><rect x="4" y="4" width="56" height="56" fill="none" stroke="currentColor" stroke-width="4"/><path d="M20 48V16h14c7 0 11 4 11 10 0 5-3 8-7 9l9 13h-8l-8-12h-4v12zm7-18h6c3 0 5-1 5-4s-2-4-5-4h-6z"/></svg>'''

def footer():
    nav = ''.join((f'<li><a role="button" data-goto="{u(h)}" tabindex="0">{E(t.upper())}</a></li>' if h == '/contact' else f'<li><a href="{u(h)}">{E(t.upper())}</a></li>') for t, h in [('Home','/')]+NAV[:2]+[('Home Valuation','/home-valuation'),('Search Homes','/home-search/listings'),("Let's Connect",'/contact')])
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="site-footer__logo"><img src="{u(LOGO_DARK)}" alt="Compass" width="210" height="27" loading="lazy"></div>
    <div class="site-footer__top">
      <div class="site-footer__agent">
        <p class="site-footer__name">Valerie Zatt</p>
        <div class="site-footer__cols">
          <div><p class="label">Contact</p><p><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
          <div><p class="label">Office</p><p>7863 Girard Avenue #210<br>La Jolla CA 92037</p></div>
        </div>
      </div>
      <div class="site-footer__social">{socials(SOCIALS)}</div>
    </div>
    <nav class="site-footer__nav" aria-label="Footer"><p class="label">Navigation</p><ul>{nav}</ul></nav>
    <div class="site-footer__legal">
      <p class="site-footer__dre">VALERIE ZATT | CA DRE# 01444780<br>COMPASS CALIFORNIA III, INC. | CA DRE# 01527365</p>
      <p class="small">This information is deemed reliable but not guaranteed. You should rely on this information only to decide whether or not to further investigate a particular property. BEFORE MAKING ANY OTHER DECISION, YOU SHOULD PERSONALLY INVESTIGATE THE FACTS (e.g. square footage and lot size) with the assistance of an appropriate professional. You may use this information only to identify properties you may be interested in investigating further. All uses except for personal, non-commercial use in accordance with the foregoing purpose are prohibited. Redistribution or copying of this information, any photographs or video tours is strictly prohibited. This information is derived from the Internet Data Exchange (IDX) service provided by San Diego MLS. Displayed property listings may be held by a brokerage firm other than the broker and/or agent responsible for this display. The information and any photographs and video tours and the compilation from which they are derived are protected by copyright. Compilation &copy; 2026 San Diego MLS.</p>
      <p class="small">Valerie Zatt is a real estate salesperson licensed by the state of California affiliated with Compass. <a href="http://compass.com" target="_blank" rel="noopener">Compass</a> is a real estate broker licensed by the state of California and abides by equal housing opportunity laws. All material presented herein is intended for informational purposes only. Information is compiled from sources deemed reliable but is subject to errors, omissions, changes in price, condition, sale, or withdrawal without notice. No statement is made as to accuracy of any description. All measurements and square footages are approximate. This is not intended to solicit property already listed. Nothing herein shall be construed as legal, accounting or other professional advice outside the realm of real estate brokerage.</p>
      <div class="site-footer__marks"><img src="{u('/assets/img/realtor-eho-dark.png')}" alt="REALTOR&reg; and Equal Housing Opportunity" width="100" height="52" loading="lazy"></div>
    </div>
    <div class="site-footer__bottom">
      <span>Copyright &copy; 2026</span>
      <a href="{u('/terms-and-conditions')}">Privacy Policy</a>
      <a href="{u('/sitemap')}">Sitemap</a>
    </div>
  </div>
</footer>'''

# ---------- section renderers ----------
def r_hero_video(s, p):
    return f'''<section class="hero hero--video">
  <video class="hero__media" autoplay muted loop playsinline preload="metadata" poster="{u(s.get('poster') or '')}"><source src="{u('/assets/video/hero.mp4')}" type="video/mp4"></video>
  <div class="hero__shade"></div>
  <div class="wrap hero__content">
    <div class="hero__text"><p class="pretitle">{E(s['pretitle'])}</p>
    <h1 class="hero__title">{E(s['title'])}</h1>
    <p class="hero__sub">{E(s['subtitle'])}</p></div>
    <form class="hero__search" onsubmit="return false" aria-label="Property search (coming soon)">
      <input type="text" disabled placeholder="Search coming soon" aria-label="Property search coming soon">
      <a class="hero__search-btn" href="{u('/home-search/listings')}">Search</a>
    </form>
  </div>
</section>'''

INTRO_DOWN_SRC = '''<a class="intro__down" href="#main-content" aria-label="Scroll to content"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></a>'''

def r_intro(s, p):
    k = s.get('kind')
    image = s.get('img') or s.get('bgimg') or s.get('css', {}).get('bgurl')
    if k == 'blog':
        image = s.get('img') or image
        sub = POSTSUB.get(p['path'], '') if p else ''
        subh = f'<div class="intro__sub">{E(sub)}</div>' if sub else ''
        himg = f'<img class="intro__bgimg" src="{u(image)}" alt="{E(s.get("alt") or "")}" decoding="async">' if image else ''
        return f'''<section class="intro intro--post" style="background-color:#1a1a1a">{himg}<div class="intro__shade"></div><div class="intro__postbox"><h1 class="h-post">{E(s['title'])}</h1>{subh}{INTRO_DOWN_SRC}</div><p class="intro__date wrap">{E(s['desc'])}</p></section>'''
    if k == 'hood':
        down = re.search(r'<a class="intro__down".*?</a>', INTRO_DOWN_SRC).group(0)
        return f'''<section class="intro intro--hood"{bg_inline(image, s)}><div class="intro__hoodbox"><p class="pretitle">{E(s['pretitle'])}</p><h1 class="h1">{E(s['title'])}</h1><p class="intro__coords">{E(s['desc'])}</p>{down}</div></section>'''
    return f'''<section class="intro intro--page"{bg_inline(image, s)}><div class="intro__box"><h1 class="h1">{E(s['title'])}</h1><a class="intro__down" href="#main-content" aria-label="Scroll to content"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></a></div></section>'''

def bg_inline(image, s):
    ov = s.get('css', {}).get('overlay', 'rgba(0,0,0,.4)')
    if image:
        return f' style="background-image:linear-gradient({ov},{ov}),url({u(image)})"'
    return ' style="background-color:#1a1a1a"'

POSTSUB = json.load(open(os.path.join(ROOT, 'src', 'post-subtitles.json')))
SITE_ORIGIN = 'https://kinggavint.github.io'
SHARE_ICONS = {
 'facebook': '<path d="M14 8V6.5c0-.8.2-1.3 1.4-1.3H17V2.2C16.7 2.1 15.6 2 14.4 2 11.9 2 10.2 3.5 10.2 6.3V8H7.5v3.3h2.7V22H14V11.3h2.8l.4-3.3z"/>',
 'twitter': '<path d="M4 4l6.8 9L4.2 20h1.9l5.6-6 4.4 6H20l-7.1-9.5L19.2 4h-1.9l-5.1 5.5L8.1 4zm2.6 1.4h1.2l9.6 13.2h-1.2z"/>',
 'envelope': '<path d="M3 6h18v12H3zm1.8 1.8v.4l7.2 5.200 7.200-5.200v-.4zm0 2.700v5.700h14.400v-5.700L12 15.700z"/>',
 'linkedin': '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.7-2 4 0 4.7 2.6 4.7 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/>'}
def share_block(p, s):
    from urllib.parse import quote
    url = SITE_ORIGIN + u(p['path']) + '/'
    desc = p.get('description') or ''
    title = p.get('title') or ''
    links = [('facebook', 'Facebook', 'https://www.facebook.com/sharer/sharer.php?u=' + quote(url, safe='') + '&quote=' + quote(desc)),
             ('twitter', 'X', 'https://twitter.com/intent/tweet?url=' + quote(url, safe='') + '&text='),
             ('envelope', 'Email', 'mailto:?subject=' + quote(title) + '&body=' + quote(desc + ' - ' + url)),
             ('linkedin', 'LinkedIn', 'https://www.linkedin.com/shareArticle?mini=true&url=' + quote(url, safe='') + '&description=' + quote(desc))]
    items = ''.join(f'<li><a href="{E(h)}" target="_blank" rel="noopener" aria-label="Share on {n}"><svg viewBox="0 0 24 24" aria-hidden="true">{SHARE_ICONS[k]}</svg></a></li>' for k, n, h in links)
    return f'<div class="post-share"><h6 class="post-share__title">Share</h6><ul class="post-share__list">{items}</ul></div>'

def r_rich(s, p):
    k = s.get('kind')
    cls = {'post': 'prose prose--post', 'hood': 'prose prose--hood', 'text': 'prose prose--wide', 'faq': 'prose prose--faq'}.get(k, 'prose prose--wide')
    bg = s.get('css', {}).get('bgcolor', '#fff')
    share = share_block(p, s) if (k in ('post', 'hood') and p) else ''
    if k == 'hood' and share:
        share = re.sub(r'<li><a [^>]*linkedin.*?</li>', '', share).replace('class="post-share"', 'class="post-share nshare"')
    return f'<section class="sec sec--rich" style="background-color:{bg}"><div class="wrap"><div class="{cls}">{fix_html(s["html"])}{share}</div></div></section>'

def r_standard_cta(s, p):
    if not (s.get('title') or s.get('html') or s.get('img')): return ''
    buttons = ''.join(btn(b['text'], b['href'], 'dark' if not s.get('bgimg') else 'light') for b in s.get('buttons', []))
    h_=s.get('html') or ''
    split_h2 = f'<h2>{E(s["title"])}</h2>' if (s.get('title') and '<h2' not in h_ and '<h1' not in h_) else ''
    if s.get('img'):
        return f'''<section class="sec split split--{s.get('side','left')}"{bgstyle(s)}><div class="split__media">{img(s['img'], s.get('alt',''))}</div><div class="split__body prose">{split_h2}{fix_html(s.get('html') or '')}{('<div class="btns">'+buttons+'</div>') if buttons else ''}</div></section>'''
    tone = 'on-image' if s.get('bgimg') else 'plain'
    return f'''<section class="sec cta cta--{tone}"{bgstyle(s)}><div class="wrap cta__in"><h2 class="h2">{E(s['title'])}</h2><p>{E(s['text'])}</p>{('<div class="btns">'+buttons+'</div>') if buttons else ''}</div></section>'''

def r_gallery_menu(s, p):
    cards = ''.join(f'<a class="tile" href="{u(i["href"] or "/contact")}">{img(i["img"], i["alt"])}<span class="tile__shade"></span><h3 class="tile__title">{E(i["title"])}</h3></a>' for i in s['items'])
    return f'<section class="sec tiles"><div class="wrap tiles__grid">{cards}</div></section>'

def r_agent_card(s, p):
    paras = ''.join(f'<p>{E(x)}</p>' for x in s['paras'])
    b = ''.join(btn(x['text'], x['href']) for x in s['buttons'])
    return f'''<section class="sec agent"><div class="wrap agent__grid">
  <div class="agent__photo">{img(s['img'], s['alt'])}<div class="agent__badge"><p class="pretitle pretitle--line">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2><p>{E(s['tagline'])}</p></div></div>
  <div class="agent__body">{paras}<div class="btns">{b}</div><div class="agent__license"><span>{E(s['license_label'])}</span><span>{E(s['license'])}</span></div>{socials(s['socials'])}</div>
</div></section>'''

def r_stats(s, p):
    bg = s.get('css', {}).get('bgcolor', '#fff')
    items = ''.join(f'<li class="stat">{img(i["img"], "", "stat__icon")}<p class="stat__value">{E(i["value"])}</p><p class="stat__desc">{E(i["desc"])}</p></li>' for i in s['items'])
    return f'<section class="sec stats" style="background-color:{bg}"><div class="wrap"><ul class="stats__list stats__list--{len(s["items"])}">{items}</ul></div></section>'

def r_testimonials_slider(s, p):
    slides = ''.join(f'<figure class="tslide{" is-active" if n==0 else ""}"><blockquote>&ldquo;{E(i["text"])}&rdquo;</blockquote><figcaption>{E(i["author"])}</figcaption></figure>' for n, i in enumerate(s['items']))
    b = ''.join(btn(x['text'], x['href'], 'outline-light') for x in s['buttons'])
    return f'''<section class="sec testimonials"{bgstyle(s)}><div class="wrap testimonials__in">
  <p class="pretitle pretitle--line">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2>
  <div class="tslider" data-slider><button class="arrow arrow--prev" type="button" aria-label="Previous testimonial"></button><div class="tslider__track"><div class="tslider__list">{slides}</div></div><button class="arrow arrow--next" type="button" aria-label="Next testimonial"></button></div>
  <div class="btns btns--center">{b}</div></div></section>'''

def r_home_valuation(s, p):
    return f'''<section class="sec valuation"{bgstyle(s)}><div class="wrap valuation__grid">
  <div class="valuation__info"><p class="pretitle pretitle--line">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2><p>{E(s['text'])}</p></div>
  <div class="valuation__box"><ol class="steps"><li class="is-on">1</li><li>2</li><li>3</li></ol>
    <form onsubmit="return false" aria-label="Home valuation (placeholder)"><label for="hv-{id(s)}">Enter your address to begin</label><input id="hv-{id(s)}" type="text" placeholder="Type address" disabled><button type="button" class="pill pill--muted" disabled>Continue</button></form>
    <p class="placeholder-note">Home valuation form placeholder. Not connected yet.</p></div>
</div></section>'''

def r_hood_slider(s, p):
    lst = ''.join(f'<li><button type="button" data-i="{n}"{" class=is-on" if n==0 else ""}>{E(i["name"])}</button></li>' for n, i in enumerate(s['items']))
    cards = ''.join(f'<article class="hcard{" is-on" if n==0 else ""}" data-i="{n}"{"" if n==0 else " inert"}>{img(i["img"], i["alt"])}<div class="hcard__box"><h3>Explore {E(i["name"])}</h3><p>{E(i["coords"] or HOOD_COORDS.get(i["name"], ""))}</p><a href="{u(i["href"])}">Read More</a></div></article>' for n, i in enumerate(s['items']))
    b = ''.join(btn(x['text'], x['href']) for x in s['buttons'])
    return f'''<section class="sec hoods" data-hoods><div class="wrap"><div class="sec-head"><p class="pretitle pretitle--line">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2></div>
<div class="hoods__grid"><div class="hoods__list"><ul data-hood-names>{lst}</ul><div class="hoods__arrows"><button type="button" class="arrow arrow--prev" aria-label="Previous neighborhoods" data-hood-prev></button><button type="button" class="arrow arrow--next" aria-label="Next neighborhoods" data-hood-next></button></div><div class="btns">{b}</div></div><div class="hoods__cards">{cards}</div></div></div></section>'''

def r_blog_slider(s, p):
    items = s['items']
    if not items: return ''
    b = ''.join(btn(x['text'], x['href']) for x in s['buttons'])
    slides = ''
    for k in range(0, len(items), 4):
        cards = ''
        for i in items[k:k+4]:
            tag = f'<span class="bcard__tag">{E(i["tag"])}</span>' if i.get('tag') else ''
            cards += f'<a class="bcard" href="{u(i["href"])}"><div class="bcard__img">{img(i["img"], i["alt"])}{tag}</div><h3 class="bcard__title">{E(i["title"])}</h3></a>'
        slides += f'<div class="bslide{" is-active" if k == 0 else ""}"{"" if k == 0 else " inert"}>{cards}</div>'
    return f'''<section class="sec blogs"><div class="wrap"><div class="sec-head center"><p class="pretitle">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2></div>
<div class="bcarousel" data-bslider><div class="bcarousel__track">{slides}</div></div><div class="bcarousel__foot"><div class="btns">{b}</div><div class="bcarousel__arrows"><button class="arrow arrow--prev" type="button" aria-label="Previous blog posts" data-bprev></button><button class="arrow arrow--next" type="button" aria-label="Next blog posts" data-bnext></button></div></div></div></section>'''

def r_work_with(s, p):
    return f'''<section class="sec workwith"{bgstyle(s, 'rgba(0,0,0,.2)')}><div class="workwith__box">
  <p class="pretitle">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2><p>{E(s['text'])}</p>
  {btn("Let's Connect", '/contact', 'light')}
  <p class="workwith__or"><span></span>or<span></span></p>
  <p class="workwith__call">Call us at <a href="{TEL}">{E(s['phone'] or PHONE)}</a></p>
</div></section>'''

def r_instagram(s, p):
    return ''

BIO_HTML = ''.join(f'<p>{E(t)}</p>' for t in json.load(open(os.path.join(ROOT, 'src', 'about-bio.json'))))

def r_agent_bio(s, p):
    rows = ''.join(f'<li><span class="label">{E(a)}</span><span>{contact_link(a, b)}</span></li>' for a, b in s['contact'])
    return f'''<section class="sec bio" id="main-content"><div class="wrap bio__grid"><div class="bio__photo">{img(s['img'], s['alt'])}</div>
<div class="bio__body"><h2 class="h2">{E(s['name'])}</h2><p class="label">{E(s['position'])}</p><div class="prose bio__text" data-collapse>{BIO_HTML}</div><button type="button" class="readmore" data-toggle>Read More</button>{socials(s['socials'])}</div></div>
<div class="wrap bio__contact"><h3 class="h3">{E(s['contact_title'])}</h3><ul class="contact-rows">{rows}</ul></div></section>'''

def contact_link(label, val):
    if '@' in val: return f'<a href="mailto:{val}">{E(val)}</a>'
    if 'phone' in label.lower(): return f'<a href="{TEL}">{E(val)}</a>'
    return E(val)

def r_contact_form(s, p):
    return f'''<section class="sec contactf" id="main-content"><div class="wrap contactf__grid"><div><h2 class="h2">{E(s['title'])}</h2>
<p>VALERIE ZATT | CA DRE# 01444780<br><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<form class="form" onsubmit="return false" aria-label="Contact form (placeholder)">
<label>Name<input type="text" disabled></label><label>Phone<input type="tel" disabled></label><label>Email<input type="email" disabled></label><label>Your Message<textarea rows="4" disabled></textarea></label>
<label class="form__consent"><input type="checkbox" name="termsAccepted" disabled> <span>I agree to be contacted by Valerie Zatt via call, email, and text for real estate services. To opt out, you can reply 'stop' at any time or reply 'help' for assistance. You can also click the unsubscribe link in the emails. Message and data rates may apply. Message frequency may vary. <a href="{u('/privacy-policy')}">Privacy Policy</a>.</span></label>
<button type="button" class="pill pill--dark" disabled>Send Message</button></form></div></section>'''

def r_image_text(s, p):
    paras = ''.join(f'<p>{E(x)}</p>' for x in s['paras'])
    return f'<section class="sec split split--left imgtext"><div class="split__body prose"><h2 class="h2">{E(s["title"])}</h2>{paras}</div><div class="split__media">{img(s["img"], s["alt"])}</div></section>'

def r_text_grid(s, p):
    bg = s.get('css', {}).get('bgcolor', '#fff')
    if bg.upper() == '#FFFFFF' and s.get('css', {}).get('color', '').upper() == '#FFFFFF': bg = '#fff'
    items = ''.join(f'<div class="tgrid__item prose">{(("<h4>"+E(i["title"])+"</h4>") if i["title"] and "<h4>" not in i["html"] else "")}{fix_html(i["html"])}</div>' for i in s['items'])
    head = f'<h2 class="h2 center">{E(s["title"])}</h2>' if s['title'] else ''
    return f'<section class="sec tgrid" style="background-color:{bg}"><div class="wrap">{head}<div class="tgrid__cols tgrid__cols--{min(len(s["items"]),4)}">{items}</div></div></section>'

def r_simple_cta(s, p):
    bg = s.get('css', {}).get('bgcolor', '#000')
    b = ''.join(btn(x['text'], x['href'], 'white', False) for x in s['buttons'])
    return f'<section class="sec simplecta" style="background-color:{bg}"><div class="wrap simplecta__in"><h2 class="h2">{E(s["text"])}</h2>{b}</div></section>'

def r_timeline(s, p):
    bg = s.get('css', {}).get('bgcolor', '#fff')
    rows = ''.join(f'<li class="tl__row"><div class="tl__tag"><span>{E(i["tag"])}</span></div><div class="tl__text prose">{("<h4>"+E(i["name"])+"</h4>") if i["name"] else ""}{fix_html(i["html"])}</div></li>' for i in s['items'])
    return f'<section class="sec tl" style="background-color:{bg}"><div class="wrap"><h2 class="h2 center">{E(s["title"])}</h2><p class="center sub">{E(s["subtitle"])}</p><ul class="tl__list">{rows}</ul></div></section>'

def r_video_cta(s, p):
    story = f'<div class="vcta__story">{fix_html(s["story_html"])}</div>' if s.get('story_html') else ''
    return f'''<section class="sec vcta"{bgstyle(s)}><div class="wrap vcta__in"><h2 class="h2">{E(s['title'])}</h2><p>{E(s['subtitle'])}</p>{story}
<a class="pill pill--white" href="https://www.compass.com/concierge/" target="_blank" rel="noopener">Play Video</a></div></section>'''

def r_idx_placeholder(s, p):
    return f'<section class="sec idx"><div class="wrap"><h2 class="h2">{E(s.get("title") or "Property Listings")}</h2><div class="idx__box"><p class="pretitle">Coming soon</p><p>Property search is coming soon. Live listings will connect here once the San Diego MLS feed is set up.</p>{btn("Contact Valerie", "/contact")}</div></div></section>'

HOODPOI = json.load(open(os.path.join(ROOT, 'src', 'hood-poi.json')))
def r_poi_placeholder(s, p):
    d = HOODPOI.get((p or {}).get('path', '').split('/')[-1]) if p else None
    if not d:
        return f'<section class="sec poi"><div class="wrap"><h2 class="h2">{E(s.get("title") or "")}</h2></div></section>'
    sc = ''.join(f'<div class="nscore"><div class="nscore__chart" style="--p:{E(v)}%"><span>{E(v)}</span></div><div><h6>{E(t)}</h6><small>{E(l)}</small></div></div>' for v, t, l in d['scores'])
    rows = ''.join(f'<tr><td><span class="npoi__name">{E(n)}</span>{("<span class=npoi__addr>" + E(a) + "</span>") if a else ""}</td><td>{E(c)}</td><td>{E(mi)} miles</td><td>{E(rv)}</td><td>{E(rt)}</td></tr>' for n, a, c, mi, rv, rt in d["rows"][:10])
    return f'''<section class="sec poi"><div class="wrap"><h2 class="h2">{E(d["title"])}</h2><p class="poi__lead">{E(d["desc"])}</p><div class="nscores">{sc}</div>
<h3 class="npoi__title">Points of Interest</h3><div class="npoi__chips" aria-label="Business categories"><button type="button" class="npoi__chip is-on" disabled>All</button><button type="button" class="npoi__chip" disabled>Restaurants</button><button type="button" class="npoi__chip" disabled>Shopping</button><button type="button" class="npoi__chip" disabled>Active</button><button type="button" class="npoi__chip" disabled>Beauty</button><button type="button" class="npoi__chip" disabled>Nightlife</button></div>
<div class="npoi"><table class="npoi__table"><thead><tr><th>Name</th><th>Category</th><th>Distance</th><th>Reviews</th><th>Rating</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>'''

def r_map_placeholder(s, p):
    return f'<section class="sec mapph"><div class="mapph__box"><p>Map coming soon</p></div></section>'

def r_gallery(s, p):
    if not s['items']: return ''
    return '<section class="sec gallery"><div class="wrap gallery__grid">' + ''.join(img(i['img'], i['alt']) for i in s['items']) + '</div></section>'

def r_blog_list(s, p):
    heads = {}
    for pp in C['pages']:
        for ss in pp['sections']:
            if ss['type'] == 'blog_slider':
                for it in ss['items']: heads[it['href']] = it['title']
    cards = []
    for n, path in enumerate(C['blog_order']):
        bp = PAGES.get(path)
        if not bp: continue
        intro = bp['sections'][0] if bp['sections'] else {}
        tag = BLOG_TAGS.get(path, '')
        head = heads.get(path) or intro.get("title", "")
        tg = f'<span class="bl-item__tag">{E(tag)}</span>' if tag else ''
        cards.append(f'<a class="bl-item" href="{u(path)}" data-tag="{E(tag)}"><div class="bl-item__img">{img(intro.get("img"), intro.get("alt",""))}{tg}</div><div class="bl-item__body"><p class="bl-item__date">{E(intro.get("desc",""))}</p><h3 class="bl-item__title">{E(head)}</h3><span class="bl-item__more">Read more</span></div></a>')
    cats = ''.join(f'<li><button type="button" data-cat="{c}"{" class=is-on" if c=="All" else ""}>{c}</button></li>' for c in ['All', 'Lifestyle', 'Real Estate'])
    return f'''<section class="sec bloglist" id="main-content"><div class="wrap"><div class="sec-head center"><p class="pretitle">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2><p class="bloglist__lead">{E(s['text'])}</p><ul class="cats">{cats}</ul></div>
<div class="bloglist__grid" data-paginate="6">{''.join(cards)}</div><nav class="pager" aria-label="Blog pages"></nav></div></section>'''

def r_hood_list(s, p):
    cards = ''.join(f'<a class="ncard" href="{u(i["href"])}">{img(i["img"], i["alt"])}<h4>{E(i["name"])}</h4><p>{E(i["coords"])}</p><span class="bcard__more">Read more</span></a>' for i in s['items'])
    return f'<section class="sec hoodlist" id="main-content"><div class="wrap"><div class="sec-head center"><p class="pretitle">{E(s["pretitle"])}</p><h2 class="h2">{E(s["title"])}</h2></div><div class="hoodlist__grid" data-paged="6">{cards}</div><nav class="lp-pagination" aria-label="Pagination" data-pagination hidden><ul><li class="pg-prev"><a role="button" href="#" aria-label="Previous page">&laquo;</a></li><li><a role="button" href="#" data-pg="1" aria-current="page">1</a></li><li><a role="button" href="#" data-pg="2">2</a></li><li class="pg-next"><a role="button" href="#" aria-label="Next page">&raquo;</a></li></ul></nav></div></section>'

PROPS = json.load(open(os.path.join(ROOT, 'src', 'properties.json')))
ICON_BED = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 12V4h1.5v3.5H13V12h-1.3v-1.7H3.3V12zM4.5 5h3v2h-3z" fill="currentColor"/></svg>'
ICON_BATH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h12v1.5c0 1.7-1 3-2.6 3.4L12 14H4l.6-1.1C3 12.500 2 11.200 2 9.500zM4 8V4.500A1.500 1.500 0 0 1 5.500 3c.8 0 1.500.5 1.500 1.300" fill="none" stroke="currentColor" stroke-width="1.200"/></svg>'
ICON_SQFT = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 3h10v10H3zM3 6h3M10 3v3" fill="none" stroke="currentColor" stroke-width="1.200"/></svg>'
def prop_card(c, n):
    facts = ''.join(f'<span class="ptag">{ [ICON_BED, ICON_BATH, ICON_SQFT][min(i,2)] if len(c["facts"])==3 else (ICON_BED if "Bed" in f else ICON_BATH if "Bath" in f else ICON_SQFT)}{E(f)}</span>' for i, f in enumerate(c['facts']))
    link = u('/properties/' + c['href'].split('/properties/')[1])
    return f'''<a class="pitem" href="{link}" data-price="{c.get('priceNum',0)}" data-sqft="{c.get('sqft',0)}" data-addr="{E(c['addr'].lower())}" hidden>
  <div class="pitem__img"><span class="ptag ptag--status">{E(c['tag'])}</span>{img(c['img'], c['alt'])}</div>
  <div class="pitem__info"><div class="pitem__top"><p class="pitem__addr">{E(c['addr'])}</p><h4 class="pitem__price">{E(c['price'])}</h4><div class="pitem__facts">{facts}</div></div>
  <div class="pitem__bottom"><p class="pitem__label">Property description</p><p class="pitem__desc">{E(c['desc'])}</p><span class="btn btn--dark btn--sm"><span>Property Details</span></span></div></div></a>'''
def r_properties_list(s, p):
    featured = 'Featured' in s['title']
    cards = '' if featured else ''.join(prop_card(c, n) for n, c in enumerate(PROPS['cards']))
    filt = f'''<div class="pfilters">
  <div class="pfilters__row"><label class="pf-search"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.500" fill="none" stroke="currentColor" stroke-width="1.300"/><path d="m10.500 10.500 3 3" stroke="currentColor" stroke-width="1.300"/></svg><input type="text" placeholder="Search by address" data-f="search"></label>
  <button type="button" class="pf-select">Select neighborhood<i></i></button><button type="button" class="pf-select">Rental availability<i></i></button></div>
  <div class="pfilters__row pfilters__row--sliders">
   <div class="pf-range" data-range="price" data-min="500000" data-max="50000000"><span class="pf-range__label">Sales Price</span><span class="pf-range__v" data-lo>&lt;$500 K</span><span class="pf-range__track"><input type="range" min="0" max="100" value="0" aria-label="Minimum price"><input type="range" min="0" max="100" value="100" aria-label="Maximum price"></span><span class="pf-range__v" data-hi>$50 M+</span></div>
   <span class="pf-div"></span>
   <div class="pf-range" data-range="sqft" data-min="500" data-max="10000"><span class="pf-range__label">Sq. Ft.</span><span class="pf-range__v" data-lo>&lt;500</span><span class="pf-range__track"><input type="range" min="0" max="100" value="0" aria-label="Minimum square feet"><input type="range" min="0" max="100" value="100" aria-label="Maximum square feet"></span><span class="pf-range__v" data-hi>10 K+</span></div>
   <button type="button" class="pf-clear" data-f="clear">Clear <svg class="pf-clear__x" viewBox="0 0 10 10" width="8" height="8" aria-hidden="true"><path d="M1 1l8 8M9 1L1 9" stroke="currentColor" stroke-width="1.4"/></svg></button></div></div>'''
    filt = '<button type="button" class="pf-toggle" aria-expanded="false">Show Filters<i></i></button>' + filt
    pager = '' if featured else '<nav class="pgn" aria-label="Pagination"></nav>'
    empty = '<p class="center muted pempty" hidden>No properties match your search.</p>' if not featured else ''
    return f'''<section class="sec propsec" data-props="{'featured' if featured else 'past'}"><div class="wrap pwrap"><div class="sec-head center"><p class="pretitle pretitle--rule">{E(s["pretitle"])}</p><h2 class="h2">{E(s["title"])}</h2></div>{filt}<div class="pcollection">{cards}</div>{empty}{pager}</div></section>'''

def r_testimonials_list(s, p):
    items = json.load(open(os.path.join(ROOT, 'src', 'testimonials-list.json')))
    li = ''.join(f'<li class="tl-item" data-full="{E(i["full"])}" data-short="{E(i["shown"])}"><div class="tl-item__body"><span class="tl-item__text">{E(i["shown"])}</span>{" <button type=button class=tl-item__more>read more</button>" if i["more"] else ""}</div><p class="tl-item__author">{E(i["author"])}</p></li>' for i in items)
    return f'<section class="sec tlist" id="main-content"><div class="wrap"><ul class="tlist__grid" data-tpaginate="4">{li}</ul><nav class="pager tpager" aria-label="Testimonial pages"></nav></div></section>'

def r_terms(s, p):
    return f'<section class="sec"><div class="wrap prose prose--wide">{TERMS_HTML}</div></section>'

R = {k[2:]: v for k, v in globals().items() if k.startswith('r_')}

HOOD_COORDS = {}
BLOG_TAGS = {}
for pp in C['pages']:
    for ss in pp['sections']:
        if ss['type'] == 'hood_list':
            for i in ss['items']: HOOD_COORDS[i['name']] = i['coords']
        if ss['type'] == 'blog_slider':
            for i in ss['items']:
                if i.get('tag'): BLOG_TAGS[i['href']] = i['tag']

TERMS_HTML = '''<h2>Terms of Use</h2>
<p><strong>Proof site draft.</strong> This is a preview build prepared by Neural Rank Labs. Final terms will be reviewed and approved before launch.</p>
<p>This website is provided for general information about real estate services offered by Valerie Zatt, CA DRE# 01444780, affiliated with COMPASS CALIFORNIA III, INC., CA DRE# 01527365. Content is provided as is and may change without notice. Nothing on this site is legal, tax or financial advice.</p>
<p>Property information, market figures and neighborhood notes are compiled from sources believed reliable but are not guaranteed. Verify any detail that matters to your decision with the appropriate professional.</p>
<p>All text, photos and graphics on this site belong to their owners and may not be copied or reused without permission. Links to outside websites are provided for convenience; we are not responsible for their content.</p>
<p>Equal Housing Opportunity. We are committed to compliance with all federal, state and local fair housing laws.</p>
<p>Questions about these terms: <a href="mailto:valeriezatt@gmail.com">valeriezatt@gmail.com</a> or (858) 882-7932.</p>'''

PRIVACY_HTML = '''<h2>Privacy Policy</h2>
<p><strong>Proof site draft.</strong> This is a preview build prepared by Neural Rank Labs. The final policy will be reviewed and approved before launch.</p>
<h3>What we collect</h3><p>If you contact Valerie Zatt by phone, email or a site form, we receive the details you choose to share, such as your name, email, phone number and message. On this proof site, forms are placeholders and do not send or store anything.</p>
<h3>How we use it</h3><p>Information you share is used only to respond to you about real estate services. We do not sell personal information.</p>
<h3>Analytics and cookies</h3><p>The launched site may use privacy-respecting analytics to understand which pages are useful. This proof site has no analytics installed.</p>
<h3>Your choices</h3><p>You can ask to see, correct or delete information you have shared by contacting <a href="mailto:valeriezatt@gmail.com">valeriezatt@gmail.com</a> or calling (858) 882-7932.</p>
<p>Valerie Zatt, CA DRE# 01444780. COMPASS CALIFORNIA III, INC. | CA DRE# 01527365. Equal Housing Opportunity.</p>'''

LD_JSON = json.dumps({"@context": "https://schema.org", "@type": "RealEstateAgent", "@id": "https://valeriezatt.com/#organization", "name": "Valerie Zatt", "url": "https://valeriezatt.com/", "email": "valerie.zatt@compass.com", "telephone": "858-882-7932", "address": {"@type": "PostalAddress", "streetAddress": "1111 Prospect Street", "addressLocality": "Del Mar", "addressRegion": "CA", "postalCode": "92037", "addressCountry": "US"}, "award": ["San Diego Business Journal 2026 Women of Influence in Real Estate", "San Diego Business Journal 2026 Top 100 Agents and Teams", "RealTrends Verified"]}, separators=(",", ":"))

def page_html(title, desc, body, path):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="googlebot" content="noindex, nofollow">
<!-- Proof preview build. Intentionally no canonical tag. -->
<!-- NR ANALYTICS PLACEHOLDER: no Neural Rank analytics ID is on file for this client. Add the GA4 tag here before launch. -->
<link rel="icon" href="{u('/assets/favicon.svg')}" type="image/svg+xml">
<link rel="preload" href="{u('/assets/fonts/tenor-sans-400.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{u('/assets/css/site.css')}">
<script type="application/ld+json">{LD_JSON}</script>
</head>
<body class="page-{re.sub(r'[^a-z0-9]+','-',path.strip('/')) or 'home'}">
<a class="skip" href="#main-content">Skip to content</a>
{header()}
<main>
{body}
</main>
{footer()}
<script src="{u('/assets/js/site.js')}" defer></script>
</body>
</html>
'''

def write(path, html_):
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/' else os.path.join(ROOT, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(html_)

def render_page(p):
    secs = []
    first_main = True
    for s in p['sections']:
        f = R.get(s['type'])
        if not f: continue
        h = f(s, p)
        if h and first_main and s['type'] not in ('hero_video', 'intro') and 'id="main-content"' not in h:
            h = h.replace('<section ', '<section id="main-content" ', 1); first_main = False
        elif 'id="main-content"' in (h or ''):
            first_main = False
        secs.append(h)
    return '\n'.join(x for x in secs if x)


# ---------- property detail pages ----------
DETAILS = json.load(open(os.path.join(ROOT, 'src', 'property-details.json')))
DTITLES = json.load(open(os.path.join(ROOT, 'src', 'detail-titles.json')))
DMETA = json.load(open(os.path.join(ROOT, 'src', 'detail-meta.json')))
HOODS = {}
for _pp in C['pages']:
    for _ss in _pp['sections']:
        if _ss['type'] in ('hood_list', 'hood_slider'):
            for _i in _ss['items']: HOODS[_i['name']] = _i
ACC_ICON = {'icon--sqft': '<path d="M5 5h10v10H5zM5 9h4M11 5v4" fill="none" stroke="#fff" stroke-width="1.300"/>',
            'icon--exterior': '<path d="M4 10 10 4l6 6v6H4z" fill="none" stroke="#fff" stroke-width="1.300"/>',
            'icon--schools': '<path d="M2 8l8-4 8 4-8 4zM5 10v4c3 2 7 2 10 0v-4" fill="none" stroke="#fff" stroke-width="1.300"/>',
            'icon--plus': '<path d="M10 4v12M4 10h12" stroke="#fff" stroke-width="1.500"/>'}
def money_nav(text):
    return E(text)
def detail_body(card, d, slug):
    name = card['addr']; short = name.split(',')[0]
    imgs = d['images']
    li_all = ''.join(f'<li><img src="{u(i)}" alt="{E(a or short)}" loading="lazy" decoding="async"></li>' for i, a in imgs)
    cells = ''.join(f'<figure class="pgal__cell pgal__cell--{n}"><img alt="" decoding="async"></figure>' for n in range(5))
    bed, bath, sq = (card['facts'] + ['', '', ''])[:3]
    def num(t): return t.split(' ')[0]
    _lab = d.get('labels') or []
    _ic = {'Bed': ICON_BED, 'Bat': ICON_BATH, 'Sq.': ICON_SQFT}
    _vals = [num(f) for f in card['facts']]
    details = ''.join(f'<li><p>{E(l)}</p><h4>{_ic.get(l[:3], "")}{E(v)}</h4></li>' for l, v in zip(_lab, _vals)) if _lab and len(_lab) == len(_vals) else ''.join(f'<li><p>{l}</p><h4>{ic}{E(v)}</h4></li>' for l, ic, v in [('Bedrooms', ICON_BED, num(bed)), ('Bathrooms', ICON_BATH, num(bath)), ('Sq.Ft.', ICON_SQFT, num(sq))] if v) if len(card['facts']) == 3 else ''.join(f'<li><p>{E(f.split(" ",1)[1] if " " in f else f)}</p><h4>{E(f.split(" ")[0])}</h4></li>' for f in card['facts'])
    view_all = '<button type="button" class="pgal__all btn btn--white btn--sm" data-open-lightbox><span>View All</span></button>' if len(imgs) > 1 else ''
    gal = f'''<section class="pgal"><div class="pgal__in"><div class="pgal__grid" data-gallery>{view_all}{cells}</div>
<p class="pgal__courtesy">{E(d['courtesy'])}</p>
<div class="pgal__row"><div class="pgal__info"><h3 class="pgal__price">{E(card['price'])}</h3><h1 class="pgal__addr">{'' if slug == 'bridge_sdmls-250045234' else E(name)}</h1></div><ul class="pgal__facts">{details}</ul><div class="pgal__arrows"><button type="button" aria-label="Previous photos" data-prev></button><button type="button" aria-label="Next photos" data-next></button></div></div></div>
<div class="lightbox" data-lightbox hidden><button type="button" class="lightbox__close" aria-label="Close gallery" data-close-lightbox>&times;</button><ol class="lightbox__list">{li_all}</ol></div></section>'''
    desc = f'<div class="pdesc__hl">{E(d["hl"])}</div>' + ((f'<div class="pdesc__more prose is-collapsed" data-collapse2><p class="pdesc__full">{E(d["full"])}</p><p class="pdesc__short">{E(d["short"])}</p><button type="button" class="readmore2" data-toggle2>Read More</button></div>' if d.get('short') else f'<div class="pdesc__more prose"><p class="pdesc__full">{E(d["full"])}</p></div>') if d['full'] else '')
    _first = {}
    for a in d['acc']: _first.setdefault(a['group'], a['title'])
    groups = {}
    for a in d['acc']:
        if a['items']: groups.setdefault(a['group'], []).append(a)
    acc_html = ''
    for g, items in groups.items():
        rows = ''
        for n, a in enumerate(items):
            body = ''.join(f'<div class="pcopy__row"><div>{E(l)}</div><div>{E(v)}</div></div>' for l, v in a['items'])
            rows += f'<div class="pacc{" is-open" if n == 0 and a["title"] == _first[g] and g in ("Overview", "Features & Amenities") else ""}"><button type="button" class="pacc__head" aria-expanded="{"true" if (n == 0 and a["title"] == _first[g]) else "false"}"><span class="pacc__icon"><svg viewBox="0 0 20 20" aria-hidden="true">{ACC_ICON.get(a["icon"], ACC_ICON["icon--plus"])}</svg></span><h4>{E(a["title"])}</h4><i></i></button><div class="pacc__body">{body}</div></div>'
        acc_html += f'<div class="pdetails__sec" id="{re.sub(r"[^a-z]+","-",g.lower())}"><h2 class="h2 h2--sm">{E(g)}</h2>{rows}</div>'
    agent = f'''<aside class="pagent"><img src="{u('/assets/img/prop-agent-avatar.webp')}" alt="{E(d.get('agent_alt',''))}" width="48" height="48"><p class="pagent__name">Valerie Zatt</p><a href="{TEL}">{PHONE}</a><a href="mailto:{EMAIL}">{EMAIL}</a></aside>'''
    agent = agent.replace('<aside class="pagent">', '<aside class="pagent pagent--side">', 1)
    agent_m = agent.replace('pagent--side', 'pagent--m')
    _k = '<div class="pdetails__sec" id="features-amenities">'
    acc_html = acc_html.replace(_k, agent_m + _k, 1) if _k in acc_html else acc_html + agent_m
    tabbar = f'<nav class="ptabs" aria-label="Property sections"><div class="wrap ptabs__in"><ul><li><a href="#description">Description</a></li><li><a href="#overview">Overview</a></li><li><a href="#features-amenities">Features &amp; Amenities</a></li></ul><a class="btn btn--dark btn--sm" href="{u('/contact')}"><span>Let\'s Connect</span></a></div></nav>'
    tabs = tabbar + f'''<section class="pdetails" id="main-content"><div class="wrap pdetails__grid"><div class="pdetails__main"><div class="pdetails__sec" id="description"><h2 class="h2 h2--sm">Property Description</h2><div class="pdesc">{desc}</div></div>{acc_html}</div><div class="pdetails__side">{agent}</div></div></section>'''
    gmap = f'https://www.google.com/maps?daddr={d["lat"]},{d["lng"]}' if d.get('lat') else ''
    mp = '' if slug == 'bridge_sdmls-250045234' else f'<section class="pmap"><div class="pmap__ph"><p>Map coming soon</p></div><div class="pmap__box">{'' if slug == 'bridge_sdmls-250045234' else '<p>' + E(DTITLES.get(slug) or short) + '</p>'}{("<a class=btn-lite href="+chr(34)+gmap+chr(34)+" target=_blank rel=noopener>Navigate</a>") if gmap else ""}</div></section>'
    hood = ''
    if d.get('hood'):
        hn = d['hood']['title'].replace('Explore ', '', 1); hi = HOODS.get(hn)
        if hi:
            hood = f'<section class="phood">{img(hi["img"], hi["alt"])}<div class="phood__box"><h4>{E(d["hood"]["title"])}</h4><p>{E(d["hood"]["sub"])}</p><a href="{u(d["hood"]["href"])}">Read more</a></div></section>'
    vt = f'<section class="pvt">{img(d["vt_img"], short)}<span class="pvt__btn">Explore in 3D</span></section>' if d.get('vt') and d.get('vt_img') else ''
    cta = f'''<section class="pcta"><div class="pcta__bg" style="background-image:linear-gradient(rgba(0,0,0,.55),rgba(0,0,0,.55)),url({u('/assets/img/prop-agent-bg.webp')})"></div><div class="pcta__box"><div class="pcta__l"><p class="pretitle">I'm Interested In</p><h2 class="h2">{E(DTITLES.get(slug) or short)}</h2><a class="btn btn--dark" href="{u('/contact')}"><span>Inquire Here</span></a></div><div class="pcta__or">or</div><div class="pcta__r"><img src="{u('/assets/img/dff4c733-1a57.webp')}" alt="{E(d.get('agent_alt',''))}" loading="lazy"><div><p class="pcta__call">Call</p><p class="pcta__name">Valerie Zatt</p><p class="small">License #01444780</p><a href="{TEL}">{PHONE}</a></div></div></div></section>'''
    tail = ''
    for ss in PAGES['/properties']['sections']:
        if ss['type'] in ('work_with', 'instagram'): tail += R[ss['type']](ss, None)
    return gal + tabs + mp + hood + vt + cta + tail

built = []
for p in C['pages']:
    path = p['path']
    if path == '/1324-cottage-lane':
        body = ''
    elif path == '/home-search/listings':
        body = f'''<section class="intro intro--page" style="background-color:#1a1a1a"><div class="intro__box"><h1 class="h1">Home Search</h1></div></section>
<section class="sec idx" id="main-content"><div class="wrap"><div class="idx__box"><p class="pretitle">Coming soon</p><h2 class="h2">Property search is coming soon</h2><p>Live listings from the San Diego MLS will be connected here. In the meantime, Valerie can send you homes that match what you are looking for.</p>{btn("Let's Connect", '/contact')}</div></div></section>'''
    else:
        body = render_page(p)
    title = p['title'] or 'Valerie Zatt'
    write(path, page_html(title, p['description'], body, path)); built.append(path)

# Property detail pages (same paths as live)
for c in PROPS['cards']:
    sl = c['href'].split('/properties/')[1]; path = '/properties/' + sl
    short = c['addr'].split(',')[0]
    write(path, page_html(DTITLES.get(sl) or short, DMETA.get(sl) or f"{c['addr']} | {c['price']} | {c['tag']} | Valerie Zatt", detail_body(c, DETAILS[sl], sl), path)); built.append(path)

# Our own pages
write('/privacy-policy', page_html('Privacy Policy | Valerie Zatt', 'Privacy policy for the Valerie Zatt website.', f'<section class="intro intro--page" style="background-color:#1a1a1a"><div class="intro__box"><h1 class="h1">Privacy Policy</h1></div></section><section class="sec" id="main-content"><div class="wrap prose prose--wide">{PRIVACY_HTML}</div></section>', '/privacy-policy')); built.append('/privacy-policy')
PT = {'/properties/' + c['href'].split('/properties/')[1]: (DTITLES.get(c['href'].split('/properties/')[1]) or c['addr']) for c in PROPS['cards']}
links = ''.join(f'<li><a href="{u(x)}">{E(PAGES[x]["title"] if x in PAGES else PT.get(x, x))}</a></li>' for x in sorted(built))
def _sm():
    import re as _re
    out = ''
    for g in json.load(open(os.path.join(ROOT, 'src', 'sitemap-live.json'))):
        li = ''
        for name, href in g['items']:
            hp = _re.sub(r'/$', '', href) or '/'
            li += f'<li><a href="{u(hp)}">{E(name)}</a></li>'
        out += f'<h2 class="sitemap__h">{E(g["h"])}</h2><ul class="sitemap">{li}</ul>'
    return out
SITEMAP_HTML = _sm()
write('/sitemap', page_html('Sitemap | Valerie Zatt', 'All pages on the Valerie Zatt website.', f'<section class="intro intro--page" style="background-color:#1a1a1a"><div class="intro__box"><h1 class="h1">Sitemap</h1></div></section><section class="sec" id="main-content"><div class="wrap prose prose--wide">{SITEMAP_HTML}</div></section>', '/sitemap')); built.append('/sitemap')
# 404
write('/404-tmp', page_html('Page not found | Valerie Zatt', '', f'<section class="intro intro--page" style="background-color:#1a1a1a"><div class="intro__box"><h1 class="h1">Page Not Found</h1></div></section><section class="sec" id="main-content"><div class="wrap prose center"><p>The page you are looking for is not here.</p>{btn("Back Home", "/")}</div></section>', '/404'))
shutil.move(os.path.join(ROOT, '404-tmp', 'index.html'), os.path.join(ROOT, '404.html')); os.rmdir(os.path.join(ROOT, '404-tmp'))
open(os.path.join(ROOT, 'robots.txt'), 'w').write('# Proof preview. Do not index.\nUser-agent: *\nDisallow: /\n')
open(os.path.join(ROOT, '.nojekyll'), 'w').write('')
json.dump(sorted(built), open(os.path.join(ROOT, 'src', 'built-pages.json'), 'w'), indent=1)
print(len(built), 'pages built')
