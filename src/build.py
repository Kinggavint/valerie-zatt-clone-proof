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
      <p class="site-footer__sdmls"><img src="{u('/assets/img/sdmls-logo.png')}" alt="San Diego MLS" width="255" height="26" loading="lazy"></p>
      <p class="small">Valerie Zatt is a real estate salesperson licensed by the state of California affiliated with Compass. <a href="http://compass.com" target="_blank" rel="noopener">Compass</a> is a real estate broker licensed by the state of California and abides by equal housing opportunity laws. All material presented herein is intended for informational purposes only. Information is compiled from sources deemed reliable but is subject to errors, omissions, changes in price, condition, sale, or withdrawal without notice. No statement is made as to accuracy of any description. All measurements and square footages are approximate. This is not intended to solicit property already listed. Nothing herein shall be construed as legal, accounting or other professional advice outside the realm of real estate brokerage.</p>
      <div class="site-footer__marks"><img src="{u('/assets/img/realtor-eho-dark.png')}" alt="REALTOR&reg; and Equal Housing Opportunity" width="100" height="52" loading="lazy"></div>
    </div>
    <div class="site-footer__bottom">
      <img class="site-footer__lplogo" src="{u('/assets/img/luxury-presence-logo.png')}" alt="Luxury Presence" width="156" height="56" loading="lazy">
      <div class="site-footer__copy">
        <div class="site-footer__powered">Powered by <a href="https://www.luxurypresence.com/" target="_blank" rel="noopener">Luxury Presence</a></div>
        <div class="site-footer__priv">
          <span>Copyright &copy; 2026</span>
          <a href="{u('/terms-and-conditions')}">Privacy Policy</a>
          <a href="{u('/sitemap')}">Sitemap</a>
        </div>
      </div>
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
  <p class="pretitle">{E(s['pretitle'])}</p><h2 class="h2">{E(s['title'])}</h2><p>{E(s['text'])}</p>{'<p class="workwith__blank" aria-hidden="true">&nbsp;</p>' if (p or {}).get('path') == '/testimonials' else ''}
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
<label class="form__consent"><input type="checkbox" name="termsAccepted" disabled> <span>I agree to be contacted by Valerie Zatt via call, email, and text for real estate services. To opt out, you can reply 'stop' at any time or reply 'help' for assistance. You can also click the unsubscribe link in the emails. Message and data rates may apply. Message frequency may vary. <a href="{u('/terms-and-conditions')}">Privacy Policy</a>.</span></label>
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
    # owner 3:49 PM: remove the static walk/bike/transit scores and Points of Interest we added; the widgets are an accepted gap
    return ''
    d = HOODPOI.get((p or {}).get('path', '').split('/')[-1]) if p else None
    if not d:
        return f'<section class="sec poi"><div class="wrap"><h2 class="h2">{E(s.get("title") or "")}</h2></div></section>'
    sc = ''.join(f'<div class="nscore"><div class="nscore__chart" style="--p:{E(v)}%"><span>{E(v)}</span></div><div><h6>{E(t)}</h6><small>{E(l)}</small></div></div>' for v, t, l in d['scores'])
    rows = ''.join(f'<tr><td><span class="npoi__name">{E(n)}</span>{("<span class=npoi__addr>" + E(a) + "</span>") if a else ""}</td><td>{E(c)}</td><td>{E(mi)} miles</td><td>{E(rv)}</td><td>{E(rt)}</td></tr>' for n, a, c, mi, rv, rt in d["rows"][:10])
    return f'''<section class="sec poi"><div class="wrap"><h2 class="h2">{E(d["title"])}</h2><p class="poi__lead">{E(d["desc"])}</p><div class="nscores">{sc}</div>
<h4 class="npoi__title">Points of Interest</h4><div class="npoi__chips" aria-label="Business categories"><button type="button" class="npoi__chip is-on" disabled>All</button><button type="button" class="npoi__chip" disabled>Restaurants</button><button type="button" class="npoi__chip" disabled>Shopping</button><button type="button" class="npoi__chip" disabled>Active</button><button type="button" class="npoi__chip" disabled>Beauty</button><button type="button" class="npoi__chip" disabled>Nightlife</button></div>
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
    return f'<section class="sec terms" id="main-content"><div class="wrap"><div class="terms-and-conditions">{TERMS_HTML}</div></div></section>'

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

TERMS_HTML = """<div class="terms-and-conditions__title-holder"><h3 class="terms-and-conditions__title">PRIVACY POLICY AND TERMS OF USE </h3></div><div class="terms-and-conditions__body"><div class="terms-and-conditions__updated-at"><p class="terms-and-conditions__paragraph">Last Updated: August 24, 2026</p></div><div class="terms-and-conditions__updated-at"><p class="terms-and-conditions__sub-heading">Introduction</p></div><div class="terms-and-conditions__body-content"><p class="terms-and-conditions__paragraph">This website (the "Site") offers information, products, and services related to real estate (the "Services") that Valerie Zatt provides. We operate this website and may use third-party contractors to support the delivery of the Services and the Site ("Service Providers").</p><p class="terms-and-conditions__paragraph">If you are a visitor to this Site, this Privacy Policy and Terms of Use applies to you and describes the policies and practices regarding the collection, use, and disclosure of your personal information in connection with your use of the Site. We act as the controller of your personal data, and our Service Providers assist us in providing the Services solely in their capacities as service providers and data processors.</p><p class="terms-and-conditions__paragraph">This Privacy Policy and Terms of Use does not apply to any websites, applications, or other online services that do not link to this Policy, including other services provided by us or by our Service Providers. If you have questions about our use of your personal information, please contact us using the information in Section 12 below.</p><ol class="terms-and-conditions__list"><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Personal Information We Collect</strong><p class="terms-and-conditions__paragraph">We collect information from you in various ways when you access or use the Site or otherwise interact with the Services. This information may include:</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Information You Provide to Us</em></strong></p><p class="terms-and-conditions__paragraph">Contact information that you provide, such as your first and last name, email address, home address, and phone number; feedback or correspondence, such as information you provide when you contact us with questions, feedback, or other correspondence; marketing information, such as your preferences and/or consents for receiving communications about our activities, events, and publications, and details about how you engage with such communications; and other information which you may provide voluntarily or that is necessary in connection with your interactions with us through the Site or Services.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Information We Obtain from Third Parties</em></strong></p><p class="terms-and-conditions__paragraph">Social media information: We may maintain pages on social media platforms, such as Facebook, LinkedIn, Instagram, and other third-party platforms. When you visit or interact with these pages, the platform providers' privacy policies will apply to your interactions and their collection, use, and processing of your personal information. You or the platforms may provide us with information through the platform, and we will treat such information in accordance with this Privacy Policy and Terms of Use.</p><p class="terms-and-conditions__paragraph">Data enrichment sources. We may obtain additional information about you from third-party data providers and publicly available sources, including property records, other public records, contact information, and professional or business information.</p><p class="terms-and-conditions__paragraph">We do not use enrichment data, and do not permit any third party to use enrichment data obtained through us, to make or assist in making any decision regarding your eligibility for housing, credit, insurance, employment, or any other benefit or transaction for which a consumer report would be required under the federal Fair Credit Reporting Act.</p><p class="terms-and-conditions__paragraph">Other sources: We may obtain your personal information from other third parties, such as third-party analytics services, marketing partners, publicly-available sources, and data providers.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>CRM and Communication Data</em></strong></p><p class="terms-and-conditions__paragraph">If you communicate with us via email, text message, or other electronic means, or if we use customer relationship management ("CRM") tools to manage our interactions with you, we may collect and process: email message content, headers, metadata, and attachments; text message content and metadata; communication timestamps, read receipts, and delivery status; contact information and communication history; and notes and records relating to our interactions with you.</p><p class="terms-and-conditions__paragraph">Our CRM services may synchronize with email accounts to facilitate communication management. When email synchronization is enabled, information from emails exchanged with you may be processed and stored, including email content, sender and recipient information, timestamps, and attachments. This data is used to provide better service, maintain accurate records, and facilitate follow-up communications.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Automatic Data Collection</em></strong></p><p class="terms-and-conditions__paragraph">We and our Service Providers may automatically log information about you, your computer or mobile device, and your interaction over time with our Services, our communications, and other online services, such as: device data (including your computer's or mobile device's operating system type and version, manufacturer and model, browser type, screen resolution, device type, IP address, unique identifiers, language settings, mobile device carrier, and general location information such as city, state, or geographic area); and online activity data (such as pages or screens you viewed, how long you spent on a page or screen, browsing history, navigation paths between pages or screens, information about your activity on a page or screen, access times, and duration of access, and whether you have opened our marketing emails or clicked links within them).</p><p class="terms-and-conditions__paragraph">We use the following tools for automatic data collection: cookies (text files that websites store on a visitor's device to uniquely identify the visitor's browser or to store information or settings in the browser); local storage technologies (like HTML5, that provide cookie-equivalent functionality but can store larger amounts of data); and web beacons (also known as pixel tags or clear GIFs, which are used to demonstrate that a webpage or email was accessed or opened, or that certain content was viewed or clicked).</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Chat and Messaging Features</em></strong></p><p class="terms-and-conditions__paragraph">If the Site offers live chat, an automated chat assistant, or a similar messaging feature, your conversations may be recorded, stored, and processed by us and by the Service Providers who operate that feature on our behalf. Please do not submit sensitive personal information through a chat feature.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">How We (and Our Service Providers) May Use Your Personal Information</strong><p class="terms-and-conditions__paragraph">We may use your personal information for the following purposes:</p><p class="terms-and-conditions__paragraph">To provide and operate our Services and our Site. We use your information to provide, operate, and improve our Services and Site; communicate with you about our Services and business including by sending announcements, updates, security alerts, and support and administrative messages; and provide support and respond to requests, questions, and feedback.</p><p class="terms-and-conditions__paragraph">To manage our relationship with you. We use CRM tools and services to maintain records of our communications, track your preferences and interests, and provide personalized service. This may include analyzing your interactions with us to better understand your needs and preferences.</p><p class="terms-and-conditions__paragraph">To send you follow-up communications: If you have opted into receiving follow-up communications, we (or our Service Providers) may from time to time send you follow-up communications as permitted by law, including through phone, email, and SMS text messages, some of which may use artificial or prerecorded voices. You may opt out of receiving such communications as set forth in Section 6 below.</p><p class="terms-and-conditions__paragraph">To send you marketing and promotional communications: If you have opted in to receive marketing and promotional communications, we (or our Service Providers) may from time-to-time send you direct marketing communications as permitted by law, including through phone, email, and SMS text messages, some of which may use artificial or prerecorded voices. You may opt out of receiving such communications as set forth in Section 6 below.</p><p class="terms-and-conditions__paragraph">To comply with law: As we or our Service Providers believe necessary or appropriate to comply with applicable laws, lawful requests, and legal process, such as to respond to subpoenas or requests from government authorities.</p><p class="terms-and-conditions__paragraph">For compliance, fraud prevention, and safety: To protect our, your, or others' rights, privacy, safety, or property (including by making and defending legal claims); enforce the terms and conditions that govern our Services; and protect, investigate, and deter against fraudulent, harmful, unauthorized, unethical, or illegal activity.</p><p class="terms-and-conditions__paragraph">To create anonymous data: We may create anonymous data from your personal information and other individuals whose personal information we collect. We make personal information into anonymous data by removing information that makes the data personally identifiable to you. We may use this anonymous data and share it with third parties for our lawful business purposes, including to analyze and improve our Services, conduct research, and promote our business.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Use of Artificial Intelligence</strong><p class="terms-and-conditions__paragraph">We use artificial intelligence ("AI") and machine learning technologies to provide and improve our Services. This section describes how AI is used in connection with the Site and Services.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>AI-Generated Content</em></strong></p><p class="terms-and-conditions__paragraph">We may use AI technologies to generate, assist with, or enhance content displayed on the Site or provided through our Services, including: property descriptions and listing information; blog posts, articles, and other written content; social media posts and marketing materials; email communications and newsletters; and advertising copy and promotional content.</p><p class="terms-and-conditions__paragraph">AI-generated content is created using large language models and other machine learning systems. While we review AI-generated content for accuracy and appropriateness, such content may contain errors, omissions, or inaccuracies. You should not rely solely on AI-generated content for important decisions, including real estate transactions, without independent verification.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>AI-Assisted Communications</em></strong></p><p class="terms-and-conditions__paragraph">We may use AI to assist with communications, including: drafting and suggesting responses to inquiries, analyzing communication patterns to improve service, providing automated responses to common questions, and prioritizing and categorizing incoming communications.</p><p class="terms-and-conditions__paragraph">When AI assists with communications, a human may review and approve messages before they are sent, though some automated responses may be sent without individual human review.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>AI-Based Analysis and Recommendations</em></strong></p><p class="terms-and-conditions__paragraph">We may use AI to analyze data and provide recommendations, including: identifying potential opportunities based on your stated preferences and behavior, suggesting properties that may match your criteria, analyzing market trends and conditions, and optimizing the timing and content of communications.</p><p class="terms-and-conditions__paragraph">These AI-based analyses and recommendations are provided for informational purposes and should not be considered professional advice. Important decisions should be made in consultation with qualified professionals. We do not use AI to make, and AI does not make, any decision that produces a legal or similarly significant effect concerning you.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Your Choices Regarding AI</em></strong></p><p class="terms-and-conditions__paragraph">You may ask us whether AI was used to generate specific content provided to you, ask that a person review any significant determination made with AI assistance, and provide feedback on AI-generated content or recommendations.</p><p class="terms-and-conditions__paragraph">To exercise these rights or ask questions about our use of AI, please contact us using the information in Section 12 below.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">How We Share Your Personal Information</strong><p class="terms-and-conditions__paragraph">We do not "sell" any personal information (as defined under applicable laws), but we may share your personal information as described below and as described elsewhere in this Privacy Policy and Terms of Use. We may share your personal information with:</p><p class="terms-and-conditions__paragraph">Internal Team, Partners, and Affiliates: Our employees and contractors, partners, and affiliates: Including to facilitate your interactions with us.</p><p class="terms-and-conditions__paragraph">Our Service Providers: Companies and individuals that provide services on our behalf or to help us provide the Services, the Site, or our business (such as hosting, information technology, CRM services, email delivery, text message and other messaging delivery, AI and machine learning services, advertising, and website analytics services).</p><p class="terms-and-conditions__paragraph">Professional advisors: We may disclose your personal information to professional advisors, such as lawyers, bankers, auditors, and insurers, where necessary in the course of the professional services that they render to us or our Service Providers.</p><p class="terms-and-conditions__paragraph">For compliance, fraud prevention, and safety: We or our Service Providers may share your personal information for the compliance, fraud prevention, and safety purposes described above.</p><p class="terms-and-conditions__paragraph">Business transfers: We (or our Service Providers) may sell, transfer, or otherwise share some or all of our (or our Service Providers') business or assets, including your personal information, in connection with a business transaction (or potential business transaction) such as a corporate divestiture, merger, consolidation, acquisition, reorganization, or sale of assets, or in the event of bankruptcy or dissolution. In such a case, we will make reasonable efforts to require the recipient to honor this Privacy Policy and Terms of Use.</p><p class="terms-and-conditions__paragraph">Other than as set forth herein, data will not be shared with third parties for marketing or promotional purposes. We will never disclose any personal information such as phone numbers and SMS consent with any third parties for marketing purposes, and we do not include telephone numbers in any list uploaded to an advertising platform.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Advertising and Tracking Technologies</strong><p class="terms-and-conditions__paragraph">We may use advertising and tracking technologies to deliver relevant advertising and measure the effectiveness of our marketing efforts.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Third-Party Advertising Platforms</em></strong></p><p class="terms-and-conditions__paragraph">We may share certain information with third-party advertising platforms, including Meta (Facebook/Instagram), Google, and other advertising networks, to: deliver targeted advertisements to you based on your interests and interactions with our Site; measure the effectiveness of our advertising campaigns; create audiences of similar users for advertising purposes ("lookalike audiences"); and track conversions and attribute advertising performance.</p><p class="terms-and-conditions__paragraph">When you interact with our Site, third-party advertising platforms may collect information through cookies, pixels, and similar technologies. This information may include your device identifiers, browsing behavior, and interactions with our advertisements.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Tracking Pixels and Conversion Events</em></strong></p><p class="terms-and-conditions__paragraph">We use tracking pixels (also known as web beacons or clear GIFs) on our Site to: track when you view or interact with our content, measure the effectiveness of our email campaigns, attribute conversions to specific advertising campaigns, and analyze user behavior on our Site. These tracking technologies may transmit information to third-party platforms, including information about the pages you visit, actions you take on our Site, and information about your device.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Interest-Based Advertising</em></strong></p><p class="terms-and-conditions__paragraph">We participate in interest-based advertising, which means that you may see our advertisements on third-party websites and platforms based on your browsing behavior and inferred interests. Third-party advertising platforms use cookies and similar technologies to collect information about your online activities across different websites and services to provide you with more relevant advertisements. Under some state privacy laws, this activity is treated as "sharing" or as "targeted advertising," and you have the right to opt out of it as described in Section 6.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Privacy Choices and Opt-Outs</strong><p class="terms-and-conditions__paragraph">You have the following choices regarding our collection and use of your personal information:</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Opting Out of Targeted Advertising, Sale, and Sharing</em></strong></p><p class="terms-and-conditions__paragraph">You may opt out of our sharing of personal information for targeted advertising at any time by selecting "Do Not Sell or Share My Personal Information" in the footer of this Site, or by contacting us using the information in Section 12. We honor an opt-out for the browser and device on which it is submitted, and, where we can reasonably associate the request with you, across your other interactions with us.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Opt-Out Preference Signals and Global Privacy Control</em></strong></p><p class="terms-and-conditions__paragraph">Your browser or a browser extension may be able to send an opt-out preference signal, such as Global Privacy Control ("GPC"). We treat a GPC signal received from your browser as a valid request to opt out of the sale or sharing of personal information associated with that browser and device.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Do Not Track</em></strong></p><p class="terms-and-conditions__paragraph">Some Internet browsers may be configured to send "Do Not Track" signals to the online services that you visit. We currently do not respond to "Do Not Track" signals, but we do respond to Global Privacy Control signals as described above. To find out more about "Do Not Track," please visit <a class="terms-and-conditions__link" href="http://www.allaboutdnt.com" target="_blank">http://www.allaboutdnt.com</a>.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Online Tracking Opt-Out</em></strong></p><p class="terms-and-conditions__paragraph">There are a number of ways to opt out of having your online activity and device data collected through our Services: blocking cookies in your browser (most browsers let you remove or reject cookies, including cookies used for interest-based advertising; to do this, follow the instructions in your browser settings; for more information about cookies, including how to see what cookies have been set on your device and how to manage and delete them, visit <a class="terms-and-conditions__link" href="https://allaboutcookies.org" target="_blank">allaboutcookies.org</a>); blocking advertising ID use in your mobile settings (your mobile device settings may provide functionality to limit use of the advertising ID associated with your mobile device for interest-based advertising purposes); and using privacy plug-ins or browsers (you can block our Services from setting cookies used for third-party analytics or interest-based ads by using a browser with privacy features, like Brave, or installing browser plugins like <a class="terms-and-conditions__link" href="https://privacybadger.org/" target="_blank">Privacy Badger</a>, <a class="terms-and-conditions__link" href="https://duckduckgo.com/" target="_blank">DuckDuckGo</a>, <a class="terms-and-conditions__link" href="https://www.ghostery.com/" target="_blank">Ghostery</a>, or <a class="terms-and-conditions__link" href="https://ublock.org/" target="_blank">uBlock Origin</a>).</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Platform Opt-Outs</em></strong></p><p class="terms-and-conditions__paragraph">The following advertising partners offer opt-out features that let you opt out of use of your information for interest-based advertising: Google (<a class="terms-and-conditions__link" href="https://adssettings.google.com/" target="_blank">https://adssettings.google.com/</a>), Facebook (<a class="terms-and-conditions__link" href="http://www.facebook.com/about/ads" target="_blank">http://www.facebook.com/about/ads</a>), and Twitter (<a class="terms-and-conditions__link" href="https://twitter.com/settings/account/personalization" target="_blank">https://twitter.com/settings/account/personalization</a>).</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Advertising Industry Opt-Out Tools</em></strong></p><p class="terms-and-conditions__paragraph">You can also use these opt-out options to limit use of your information for interest-based advertising by participating companies: Digital Advertising Alliance (<a class="terms-and-conditions__link" href="http://optout.aboutads.info/" target="_blank">http://optout.aboutads.info/</a>) and Network Advertising Initiative (<a class="terms-and-conditions__link" href="http://optout.networkadvertising.org/" target="_blank">http://optout.networkadvertising.org/</a>).</p><p class="terms-and-conditions__paragraph">Note that because these opt-out mechanisms are specific to the device or browser on which they are exercised, you will need to opt out on every browser and device that you use.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>SMS Communications Opt-Out</em></strong></p><p class="terms-and-conditions__paragraph">To opt out of receiving SMS communications, reply STOP to any SMS communication sent to you.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Email Communications Opt-Out</em></strong></p><p class="terms-and-conditions__paragraph">You may unsubscribe from email updates sent by us at any time by following the unsubscribe link in the email.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Your Privacy Rights</em></strong></p><p class="terms-and-conditions__paragraph">You have the right to submit requests about your personal information, depending on your location and the nature of your interactions with the Site and our Services. These rights may include: information about how we have collected and used your personal information (we have made this information available to you without having to request it by including it in this Privacy Policy and Terms of Use); access to a copy of the personal information that we have collected about you (where applicable, we will provide the information in a portable, machine-readable, readily usable format); correction of personal information that is inaccurate or out of date; deletion of personal information that we no longer need to provide our services or for other lawful purposes; and additional rights, such as to object to and request that we restrict our use of your personal information, and where applicable, you may withdraw your consent. Sections 14, 15, and 16 describe rights available to residents of California, of other U.S. states, and of the European Economic Area, the United Kingdom, and Switzerland.</p><p class="terms-and-conditions__paragraph">If you wish to exercise your rights, please contact us using the information in Section 12 below.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Data Retention</strong><p class="terms-and-conditions__paragraph">We retain personal information for as long as necessary to fulfill the purposes for which it was collected, including to satisfy any legal, accounting, or reporting requirements, and to provide you with the Services.</p><p class="terms-and-conditions__paragraph">The retention period for personal information depends on the context and our relationship with you: contact information and communication records are generally retained for the duration of our relationship with you and for a reasonable period thereafter to allow for follow-up communications and to comply with legal requirements; CRM data, including email synchronization data, is retained for as long as you maintain an active relationship with us, unless longer retention is required by law; transactional records may be retained to comply with legal and regulatory requirements; and marketing preferences are retained until you update them or opt out.</p><p class="terms-and-conditions__paragraph">When personal information is no longer necessary for the purposes for which it was collected, we will securely delete or anonymize it. In some cases, we may retain certain information in anonymized or aggregated form for analytical purposes.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>How We Handle Requests to Delete</em></strong></p><p class="terms-and-conditions__paragraph">When we grant a request to delete your personal information, we delete it from our systems and direct our Service Providers to do the same. We retain a record that you made the request, together with the limited identifying information needed to recognize you, so that we can continue to honor your request and can demonstrate that we honored it. We do not use that record for any other purpose, and it is not used to contact you or to market to you. If you would prefer that we retain nothing at all, you may tell us so when you make your request, and we will remove that record as well. Copies that remain in backup or disaster-recovery systems are overwritten in the ordinary course of those systems' rotation.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Third Party Services</strong><p class="terms-and-conditions__paragraph">The Site and Services may contain links to websites and other online services operated by third parties. In addition, our content may be integrated into web pages or other online services that are not associated with us. These links and integrations are not an endorsement of, or representation that we are affiliated with, any third party. We do not control websites or online services operated by third parties, and we are not responsible for their actions.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Security</strong><p class="terms-and-conditions__paragraph">We employ a number of technical, organizational, and physical safeguards designed to protect the personal information we collect. We take appropriate technical and organizational measures that provide a level of security appropriate to the risk of processing your personal data. We follow generally accepted industry standards to protect the personal data and information submitted to us, both during transmission and in storage. However, no method of transmission over the Internet, or method of electronic storage is 100% secure. Therefore, while we strive to use commercially acceptable means to protect personal data, we cannot guarantee its absolute security.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Children</strong><p class="terms-and-conditions__paragraph">The Services are not intended for use by children under 18 years of age. If we learn that we have collected personal information through the Services from a child under 18 without the consent of the child's parent or guardian as required by law, we will delete it. We do not knowingly sell or share the personal information of any consumer under 16 years of age.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">SMS Text Messaging Terms of Use</strong><ol class="terms-and-conditions__list"><li class="terms-and-conditions__paragraph">Use of SMS Text Messaging. We use SMS Text Messaging to confirm appointments, send reminders, and notify clients of schedule updates or important changes.</li><li class="terms-and-conditions__paragraph">Unsubscribing from SMS Text Messaging. You can cancel the SMS service at any time. Just text "STOP". After you send the SMS message "STOP" to us, we will send you an SMS message to confirm that you have been unsubscribed. After this, you will no longer receive SMS messages from us. If you want to join again, just sign up as you did the first time, and we will start sending SMS messages to you again.</li><li class="terms-and-conditions__paragraph">Assistance. If you are experiencing issues with the messaging program, you can reply with the keyword "HELP" for more assistance, or you can get help directly at <a class="terms-and-conditions__link" href="mailto:valerie.zatt@compass.com" target="_blank">valerie.zatt@compass.com</a>.</li><li class="terms-and-conditions__paragraph">Carrier Liability. Carriers are not liable for delayed or undelivered messages.</li><li class="terms-and-conditions__paragraph">Frequency and Data Rates. Message and data rates may apply for any messages sent to you from us and to us from you. Message frequency may vary. If you have any questions about your text plan or data plan, it is best to contact your wireless provider.</li><li class="terms-and-conditions__paragraph">Other Privacy Questions. If you have any questions regarding privacy, please read this Privacy Policy and Terms of Use.</li></ol></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">How to Contact Us</strong><p class="terms-and-conditions__paragraph">You can reach us by email at <a class="terms-and-conditions__link" href="mailto:valerie.zatt@compass.com" target="_blank">valerie.zatt@compass.com</a> or at the following mailing address:</p><p class="terms-and-conditions__paragraph"> Valerie Zatt <br/>1111 Prospect Street <br/> Del Mar, CA 92037 </p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Changes to this Privacy Policy and Terms of Use</strong><p class="terms-and-conditions__paragraph">We reserve the right to modify this Privacy Policy and Terms of Use at any time. If we make material changes to this Privacy Policy and Terms of Use, we will notify you by updating the date of this Privacy Policy and Terms of Use and posting it on this website. Where required by law, we will provide additional notice or obtain your consent.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Notice of Collection and Additional Rights for California Residents</strong><p class="terms-and-conditions__paragraph">If you are a California resident, the California Consumer Privacy Act, as amended by the California Privacy Rights Act ("CCPA"), permits you to request information, no more than once per calendar year, regarding the disclosure of your Personal Data by us to third parties, including for the third parties' direct marketing purposes. Furthermore, California residents have the following rights with respect to Personal Data we may have collected about them:</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Categories of Personal Information Collected</em></strong></p><p class="terms-and-conditions__paragraph">In the preceding 12 months, we may have collected the following categories of personal information: identifiers (such as name, email address, phone number, and IP address); personal information described in California Civil Code section 1798.80(e) (such as name, address, and telephone number); characteristics of protected classifications under California or federal law (such as gender and age); commercial information (such as property preferences and transaction history); internet or electronic network activity (such as browsing history and interactions with our Site); geolocation data (such as city and state derived from IP address); audio, electronic, or visual information (such as the contents of email, text messages, chat sessions, and session recordings); professional or employment-related information (if provided); inferences drawn from the above (such as preferences and characteristics); and sensitive personal information (only if voluntarily provided, such as account credentials).</p><p class="terms-and-conditions__paragraph">We collect these categories from you directly, from your device and browser, from our Service Providers, from social media platforms, and from third-party data providers and publicly available sources. We collect and use them for the business and commercial purposes described in Section 2. We disclose them for the business purposes and to the categories of recipients described in Section 4.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(i) Requests to Know</em></strong><br/> You have the right to request that we disclose to you: the categories of Personal Data we have collected about you; the categories of Personal Data about you we have sold or disclosed for a business purpose; the categories of sources from which we have collected Personal Data about you; the business or commercial purposes for selling or collecting Personal Data about you; the categories of Personal Data sold or shared about you, as well as the categories of third parties to whom the Personal Data was sold, by category of Personal Data for each party to whom Personal Data was sold; the specific pieces of Personal Data collected; and how long your Personal Data is retained. You may submit a request to know to the address or email address indicated in Section 12. The delivery of our response may take place electronically or by mail. We are not required to respond to requests to know more than twice in a 12-month period.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(ii) Requests to Delete or Correct</em></strong><br/> You have the right to request that we delete any Personal Data about you that we have collected, or correct Personal Data that we have about you that is inaccurate. Upon receiving a verified request to delete personal data, we will do so unless otherwise authorized by law. Where we grant a request to delete, we handle it as described in Section 7.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(iii) Authorized Agents</em></strong><br/> You may designate an authorized agent to make requests on your behalf. You must provide an authorized agent written permission to submit a request on your behalf, and we may require that you verify your identity directly with us. Alternatively, an agent that has been provided a power of attorney pursuant to Probate Code sections 4000-4465 may submit a request on your behalf.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(iv) Methods for Submitting Consumer Requests and Our Response to Requests</em></strong><br/> You may submit a request to know and requests to delete Personal Data about you via email at <a class="terms-and-conditions__link" href="mailto:valerie.zatt@compass.com" target="_blank">valerie.zatt@compass.com</a> or at the mailing address provided in Section 12.</p><p class="terms-and-conditions__paragraph">Upon receipt of a request, we may ask you for additional information to verify your identity. Any additional information you provide will be used only to verify your identity and not for any other purpose. We will acknowledge the receipt of your request within ten (10) business days of receipt. Subject to our ability to verify your identity, we will respond to your request within 45 calendar days of receipt. If we require more time (up to 90 days), we will inform you of the reason and extension period in writing. Any disclosures we provide will only cover the 12-month period preceding the verifiable consumer request's receipt. The response we provide will also explain the reasons we cannot comply with a request, if applicable. We do not charge a fee to process or respond to your verifiable consumer request unless it is excessive, repetitive, or manifestly unfounded. If we determine that the request warrants a fee, we will tell you why we made that decision and provide you with a cost estimate before completing your request.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(v) The Right to Non-Discrimination</em></strong><br/> You have the right not to be discriminated against for the exercise of your California privacy rights described above.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(vi) Selling and Sharing of Personal Data</em></strong><br/> We may use your Personal Data for the purposes described in Section 2 of this Policy, and may share your Personal Data as further described in Section 4 of this Policy. California law places certain obligations on businesses that "sell" Personal Data to third parties or "share" Personal Data with third parties for "cross-context behavioral advertising" as those terms are defined under the CCPA.</p><p class="terms-and-conditions__paragraph">We may "share" certain personal information (such as device identifiers and browsing activity) with advertising partners for cross-context behavioral advertising purposes as described in Section 5. You have the right to opt out of this sharing. To opt out, you may select "Do Not Sell or Share My Personal Information" in the footer of this Site, transmit a Global Privacy Control signal from your browser, or contact us using the information in Section 12. We do not knowingly sell or share the personal information of consumers under 16 years of age.</p><p class="terms-and-conditions__paragraph">We do not "sell" Personal Data as that term is defined under the CCPA.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>(vii) Sensitive Personal Data</em></strong><br/> Some Personal Data may be considered sensitive personal information under certain privacy laws, including the CCPA. Sensitive personal information may include, for example, government-issued identification number, information relating to a person's race or ethnic origin, political opinions or religious beliefs, physical or mental health or condition, sexual orientation, or trade union membership. It may include information about an individual's criminal offenses or convictions, as well as any other information deemed sensitive under applicable data protection laws.</p><p class="terms-and-conditions__paragraph">The CCPA provides consumers with the "right to limit" the use of their sensitive personal information to certain business purposes. We do not request sensitive personal information in connection with the use of the Site, except for account credentials which are used only to provide and secure your account. We do not use or disclose sensitive personal information for any purpose that would trigger the right to limit, and we therefore do not offer a separate limitation mechanism.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Additional Rights for Residents of Other U.S. States</strong><p class="terms-and-conditions__paragraph">If you are a resident of a state with a comprehensive consumer privacy law, including Colorado, Connecticut, Virginia, Utah, Texas, Oregon, Montana, Florida, Delaware, Iowa, Nebraska, New Hampshire, New Jersey, Tennessee, Minnesota, Maryland, Indiana, Kentucky, or Rhode Island, you may have the right, subject to the terms of your state's law, to:</p><ul class="terms-and-conditions__list"><li class="terms-and-conditions__paragraph">Confirm whether we are processing your personal information and access that information.</li><li class="terms-and-conditions__paragraph">Obtain a copy of your personal information in a portable and, to the extent technically feasible, readily usable format.</li><li class="terms-and-conditions__paragraph">Correct inaccuracies in your personal information.</li><li class="terms-and-conditions__paragraph">Delete personal information we have collected about you. Where we grant a request to delete, we handle it as described in Section 7.</li><li class="terms-and-conditions__paragraph">Opt out of the processing of your personal information for targeted advertising, for sale, or for profiling in furtherance of decisions that produce legal or similarly significant effects. We do not engage in such profiling.</li><li class="terms-and-conditions__paragraph">Obtain a list of the third parties to whom we have disclosed your personal information, where your state law provides that right.</li></ul><p class="terms-and-conditions__paragraph">To exercise any of these rights, contact us using the information in Section 12, or, to opt out of targeted advertising, select "Do Not Sell or Share My Personal Information" in the footer of this Site or transmit a Global Privacy Control signal from your browser. We honor recognized universal opt-out mechanisms where required by your state's law.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Appeals</em></strong></p><p class="terms-and-conditions__paragraph">If we decline to act on your request, you may appeal our decision by replying to our response or by contacting us at <a class="terms-and-conditions__link" href="mailto:valerie.zatt@compass.com" target="_blank">valerie.zatt@compass.com</a> with the subject line "Privacy Request Appeal." We will respond to your appeal in writing within the period required by your state's law, generally forty-five or sixty days, and will explain the reasons for our decision. If we deny your appeal, you may contact your state Attorney General to submit a complaint.</p></li><li class="terms-and-conditions__list-heading"><strong class="terms-and-conditions__strong">Residents of the European Economic Area, the United Kingdom, and Switzerland</strong><p class="terms-and-conditions__paragraph">If you are located in the European Economic Area, the United Kingdom, or Switzerland, the following applies to our processing of your personal information.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Controller</em></strong></p><p class="terms-and-conditions__paragraph">Valerie Zatt is the controller of the personal information described in this Privacy Policy and Terms of Use. Our contact details appear in Section 12.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Legal Bases for Processing</em></strong></p><p class="terms-and-conditions__paragraph">We process your personal information on the following legal bases: your consent, where you have opted in to marketing communications, non-essential cookies, or similar processing; the performance of a contract with you or steps taken at your request before entering into a contract, where you engage us in connection with a real estate transaction; compliance with a legal obligation, including record-keeping and response to lawful requests; and our legitimate interests in operating, securing, and improving the Site and the Services, understanding how visitors use the Site, and marketing our services, where those interests are not overridden by your interests or fundamental rights.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Your Rights</em></strong></p><p class="terms-and-conditions__paragraph">You have the right to request access to your personal information, rectification of inaccurate information, erasure, restriction of processing, and portability; to object to processing carried out on the basis of legitimate interests, including direct marketing; and to withdraw consent at any time without affecting the lawfulness of processing carried out before withdrawal. To exercise these rights, contact us using the information in Section 12.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>International Transfers</em></strong></p><p class="terms-and-conditions__paragraph">We and our Service Providers are located in the United States, and your personal information will be transferred to and processed in the United States and other countries that may not provide the same level of data protection as your home jurisdiction. Where we transfer personal information out of the European Economic Area, the United Kingdom, or Switzerland, we rely on appropriate safeguards, including the European Commission's Standard Contractual Clauses together with the UK International Data Transfer Addendum where applicable. You may request a copy of the safeguards we use by contacting us.</p><p class="terms-and-conditions__paragraph"><strong class="terms-and-conditions__strong"><em>Supervisory Authority</em></strong></p><p class="terms-and-conditions__paragraph">You have the right to lodge a complaint with the data protection supervisory authority in your country of residence, place of work, or the place of the alleged infringement. In the United Kingdom, that authority is the Information Commissioner's Office.</p></li></ol></div></div>"""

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
