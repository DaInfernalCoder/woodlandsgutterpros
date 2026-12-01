from pathlib import Path
from bs4 import BeautifulSoup as BS
import json,re,html,hashlib,shutil
from datetime import date
PROJECT=Path(__file__).resolve().parent.parent
ROOT=PROJECT.parent
TODAY='2026-12-01'
E=html.escape
CORE=['gutter-cleaning','gutter-installation','gutter-repair']
NAMES={'gutter-cleaning':'Gutter Cleaning','gutter-installation':'Gutter Installation','gutter-repair':'Gutter Repair'}
MERGE={'gutter-guards':('gutter-cleaning','gutter-guards'),'downspouts':('gutter-repair','downspouts'),**{k:('gutter-installation',k) for k in ['seamless-gutters','gutter-replacement','5-inch-gutters','6-inch-gutters','residential-gutters','commercial-gutters']}}
def paras(text):
 return ''.join('<p>'+E(p.strip())+'</p>' for p in text.strip().split('\n\n') if p.strip())
def sections(text):
 out=''
 for part in text.strip().split('\n## '):
  lines=part.split('\n',1)
  out+='<section><h2>'+E(lines[0].removeprefix('## '))+'</h2>'+paras(lines[1] if len(lines)>1 else '')+'</section>'
 return out
CONFIG=json.loads((PROJECT/'seo/content.json').read_text())
DATA={CONFIG['domain_slug']:CONFIG}
for slug,d in DATA.items():
 p=PROJECT; original=PROJECT/'seo/original'
 if not original.exists(): shutil.copytree(p,original,ignore=shutil.ignore_patterns('.git','.wrangler','node_modules'))
 home=BS((original/'index.html').read_text(),'html.parser')
 biz=json.loads(home.find('script',type='application/ld+json').string)
 d['biz']=biz; d['base']='https://'+slug+'.shop'; base=d['base']; name=biz['name']; phone=biz['telephone']; display=d['phone']
 brand_node=home.select_one('header .brand')
 if brand_node.find('small'):brand_node.find('small').insert_before(' ')
 brand_node.attrs.pop('aria-label',None)
 if brand_node.find('svg'):brand_node.find('svg')['aria-hidden']='true'
 brand=str(brand_node)
 cta=f'<div class="seo-actions"><a class="btn btn-call" href="tel:{phone}">Call {display}</a><a class="btn btn-book" href="/booking">Book online</a></div>'
 header=f'<header class="site-header"><div class="wrap header-inner">{brand}<nav class="site-nav" id="site-nav" aria-label="Main"><a href="/services/">Services</a><a href="/locations/">Locations</a><a href="/blog/">Blog</a><a class="btn btn-book" href="/booking">Book online</a><a class="btn btn-call" href="tel:{phone}">Call {display}</a></nav><button class="nav-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button></div></header>'
 footer=f'<footer class="site-footer seo-footer"><div class="wrap seo-footer-grid"><div><p><strong>{E(name)}</strong></p><address>{E(d["address"])}</address>{cta}</div><nav aria-label="Information"><a href="/about/">About</a><a href="/reviews/">Reviews</a><a href="/gallery/">Gallery</a><a href="/faq/">FAQ</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a><a href="/sitemap/">Sitemap</a></nav><nav aria-label="Gutter services">'+''.join(f'<a href="/services/{s}/">{NAMES[s]}</a>' for s in CORE)+'</nav></div></footer>'+f'<nav class="mobile-bar" aria-label="Contact"><a href="tel:{phone}">Call now</a><a href="/booking">Book online</a></nav>'
 pages={}; targets={}; redirects={}; meta={}
 def links(items): return '<ul class="seo-links">'+''.join(f'<li><a href="{E(url)}">{E(label)}</a></li>' for url,label in items)+'</ul>'
 def add(path,title,desc,body,kind='WebPage',extra=None,h1=None):
  h1=h1 or title
  for before,after in d.get('copy_edits',{}).items():body=body.replace(E(before),E(after))
  desc=re.sub(r'\s+', ' ', desc).strip()
  if len(desc)<150:desc+=' Read practical guidance and arrange your gutter service visit.'
  if len(desc)>160:desc=desc[:159].rsplit(' ',1)[0].rstrip('.,;:')+'…'
  if path=='/contact/':title='Contact '+name+' | Call or Book a Visit'
  elif path=='/about/':title='About '+name+' | Our Gutter Service Approach'
  elif path=='/faq/':title='Gutter Service Questions & Answers | '+name
  elif path=='/gallery/':title='Gutter & Roofline Photo Gallery | '+name
  elif path=='/sitemap/':title='Full Website Page Directory | '+name
  elif path=='/privacy/':title='Privacy and Online Visit Requests | '+name
  if len(title)>60 and path.startswith('/locations/'):
   title=title.replace(' | '+d['short'],' | Local Visit Guide')
  if len(title)<50 and '/gutter-repair-' in path:title=title.replace(' |',', TX |')
  if title=='Questions to Ask Before Sugar Land Gutter Service':title='Questions to Ask Before Sugar Land, TX Gutter Service'
  # Page titles are authored; add a useful brand suffix only where it fits.
  head=BS(str(home.head),'html.parser')
  for x in head.find_all('script'): x.decompose()
  for x in head.find_all('link',rel='preconnect'):x.decompose()
  head.title.string=title
  for key,val in [('description',desc),('og:title',title),('og:description',desc),('og:url',base+path)]:
   m=head.find('meta',attrs={'name' if key=='description' else 'property':key});m['content']=val
  head.find('link',rel='canonical')['href']=base+path
  rob=head.new_tag('meta',attrs={'name':'robots','content':'index,follow'});head.head.append(rob)
  css=head.new_tag('link',rel='stylesheet',href='/assets/seo.css');head.head.append(css)
  nodes=[{'@context':'https://schema.org','@type':kind,'@id':base+path+'#page','name':h1,'url':base+path,'isPartOf':{'@id':base+'/#website'}}]
  if path=='/':nodes=[biz,{'@context':'https://schema.org','@type':'Organization','@id':base+'/#organization','name':name,'url':base+'/','logo':biz['logo']},{'@context':'https://schema.org','@type':'WebSite','@id':base+'/#website','name':name,'url':base+'/'}]
  if extra:nodes+=extra
  if path!='/':
   crumb=[('Home','/')]
   if path.startswith('/services/') and path!='/services/':crumb.append(('Services','/services/'))
   if path.startswith('/locations/') and path!='/locations/':
    crumb.append(('Locations','/locations/'))
    for city in d['cities']:
     cp='/locations/'+city['slug']+'/'
     if path.startswith(cp) and path!=cp:crumb.append((city['name'],cp))
   if path.startswith('/blog/') and path!='/blog/':crumb.append(('Blog','/blog/'))
   crumb.append((h1,path))
   nodes.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':base+u} for i,(n,u) in enumerate(crumb)]})
  for node in nodes:
   tag=head.new_tag('script',type='application/ld+json');tag.string=json.dumps(node,ensure_ascii=False);head.head.append(tag)
  if path=='/':main=body
  else:main=f'<main id="main" class="seo-main"><div class="wrap"><p class="seo-breadcrumb"><a href="/">Home</a> / {E(h1)}</p><h1>{E(h1)}</h1>{body}<section class="seo-end"><h2>{E(d["cta_title"])}</h2>{cta}</section></div></main>'
  markup='<!doctype html><html lang="en">'+str(head.head)+'<body><a class="skip" href="#main">Skip to content</a>'+header+main+footer+'<script src="/assets/site.js" defer></script></body></html>'
  pages[path]=markup; targets[path]=h1;meta[path]={'title':title,'description':desc}
 # Extract each old service article without repeated sidebars/related navigation.
 old={}
 for s in CORE+list(MERGE):
  soup=BS((original/f'services/{s}/index.html').read_text(),'html.parser')
  main=soup.main
  for x in main.select('aside, .cta, .crumbs, .related'):x.decompose()
  for x in main.find_all(['h1']):x.decompose()
  for h in main.find_all('h2'):
   if h.get_text(strip=True) in ['Other services','Related services']:h.decompose()
  article=main.select_one('.article')
  if article:
   first=article.find('div',recursive=False);content=str(first) if first else str(article)
  else:content=str(main)
  lead=soup.select_one('.lead')
  old[s]=(str(lead) if lead else '')+content
 def citylinks(service=None):
  return links([('/locations/'+c['slug']+'/'+(service+'-'+c['slug']+'/' if service else ''),(NAMES[service]+' in ' if service else 'Gutter services in ')+c['name']) for c in d['cities']])
 for s in CORE:
  body=old[s]+sections(d['service_extra'][s])
  for alias,(dest,anchor) in MERGE.items():
   if dest==s:
    title=alias.replace('-',' ').title()
    sub=BS(old[alias],'html.parser')
    for h in sub.find_all('h2'):h.name='h3'
    body+=f'<section id="{anchor}"><h2>{E(title)}</h2>{sub}</section>'
  body+='<h2>Local service guides</h2>'+citylinks(s)
  body+='<h2>Related reading</h2>'+links([('/blog/'+b['slug']+'/',b['title']) for b in d['blogs']])
  body+='<h2>Choose another service</h2>'+links([('/services/'+a+'/',NAMES[a]) for a in CORE if a!=s])
  extra=[{'@context':'https://schema.org','@type':'Service','name':NAMES[s]+' in '+d['city'],'url':base+'/services/'+s+'/','serviceType':NAMES[s],'provider':{'@id':base+'/#business'},'areaServed':d['city']},biz]
  add('/services/'+s+'/',d['service_titles'][s],d['service_desc'][s],body,extra=extra,h1=d['core_headings'][s])
 for alias,(dest,anchor) in MERGE.items():redirects['/services/'+alias+'/']='/services/'+dest+'/#'+anchor
 # Location pages are focused, with one service page for each core intent.
 for c in d['cities']:
  cp='/locations/'+c['slug']+'/'
  body=sections(c['content'])+'<h2>Choose work for this property</h2>'+links([(cp+s+'-'+c['slug']+'/',NAMES[s]+' in '+c['name']) for s in CORE])
  body+='<h2>Explore neighboring service guides</h2>'+links([('/locations/'+a['slug']+'/',a['name']+' gutter services') for a in d['cities'] if a!=c])
  localbiz=dict(biz);localbiz['areaServed']={'@type':'Place','name':c['name']};localbiz.pop('hasOfferCatalog',None)
  add(cp,c['title'],c['desc'],body,extra=[localbiz],h1='Gutter services in '+c['name']+', TX')
  for s in CORE:
   path=cp+s+'-'+c['slug']+'/'
   body=paras(c['intro'])+sections(c['scenarios'][s])+sections(d['local_service'][s])
   body+='<h2>Plan the next step</h2>'+paras(c['plan'][s])+cta
   body+='<h2>Local navigation</h2>'+links([(cp,c['name']+' service area'),('/services/'+s+'/',NAMES[s]+' service details')]+[(cp+a+'-'+c['slug']+'/',NAMES[a]+' in '+c['name']) for a in CORE if a!=s])
   body+='<h2>The same service nearby</h2>'+links([('/locations/'+a['slug']+'/'+s+'-'+a['slug']+'/',NAMES[s]+' in '+a['name']) for a in d['cities'] if a!=c])
   body+='<h2>Read before your visit</h2>'+links([('/blog/'+d['blogs'][CORE.index(s)]['slug']+'/',d['blogs'][CORE.index(s)]['title'])])
   st={'@context':'https://schema.org','@type':'Service','name':NAMES[s]+' in '+c['name'],'url':base+path,'provider':{'@id':base+'/#business'},'areaServed':{'@type':'Place','name':c['name']}}
   add(path,NAMES[s]+' in '+c['name']+' | '+d['short'],f'{NAMES[s]} for {c["name"]}, TX. '+c['service_meta'][s],body,extra=[st,biz],h1=NAMES[s]+' in '+c['name'])
 # Old locality routes retain exact-city destinations or region-directory anchors.
 areas=d['legacy_areas']
 directory=sections(d['locations_intro'])+'<h2>Detailed local guides</h2>'+citylinks()+'<h2>Surrounding communities</h2><div class="seo-area-grid">'
 for area,aname,kind,note in areas:
  if area=='aliana':note='Aliana is a master-planned community in the Richmond area. Roof layouts and access need to be assessed at the individual property.'
  directory+=f'<section id="{area}"><h3>{E(aname)}</h3><p>{E(note)}</p></section>'
  match=next((c for c in d['cities'] if c['slug']==area),None)
  redirects['/areas/'+area+'/']=('/locations/'+match['slug']+'/') if match else '/locations/#'+area
 directory+='</div><h2>Choose the work</h2>'+links([('/services/'+s+'/',NAMES[s]+' scope and preparation') for s in CORE])
 add('/locations/',d['locations_title'],d['locations_desc'],directory,h1='Gutter service areas around '+d['city'])
 redirects['/areas/']='/locations/'
 for b in d['blogs']:
  path='/blog/'+b['slug']+'/'
  body=f'<p class="seo-byline">By {E(name)} · Published <time datetime="{TODAY}">December 1, 2026</time></p>'+sections(b['content'])
  body+='<h2>Useful service pages</h2>'+links([('/services/'+s+'/',NAMES[s]+' in '+d['city']) for s in CORE])+citylinks()
  body+='<h2>Sources and further reading</h2>'+links([(u,t) for u,t in b['sources']])
  node={'@context':'https://schema.org','@type':'BlogPosting','headline':b['title'],'author':{'@type':'Organization','name':name,'url':base+'/about/'},'datePublished':TODAY,'dateModified':TODAY,'image':biz['image'],'publisher':{'@type':'Organization','name':name,'logo':{'@type':'ImageObject','url':biz['logo']}},'mainEntityOfPage':base+path}
  add(path,b['title'],b['desc'],body,'Article',extra=[node])
 add('/blog/',d['blog_title'],d['blog_desc'],paras(d['blog_intro'])+links([('/blog/'+b['slug']+'/',b['title']) for b in d['blogs']]),'CollectionPage',h1=d['city']+' gutter care guides')
 # Useful, honest supporting pages without unverified review claims or stock-work claims.
 for route,content in d['support'].items():
  body=sections(content['content'])
  if route=='gallery':
   gallery_intro=body;body='<div class="seo-gallery">'
   for img in home.select('main img'):
    clone=BS(str(img),'html.parser').img
    clone['loading']='lazy';clone['decoding']='async';clone.attrs.pop('fetchpriority',None)
    body+='<figure>'+str(clone)+'<figcaption>'+E(clone.get('alt','Gutter and roof details'))+'</figcaption></figure>'
   body+='</div>'+gallery_intro
  if route=='reviews' and d.get('review'):body+=f'<p><a href="{d["review"]}">Read or leave a review on Google</a></p>'
  if route=='contact':body+=f'<address>{E(name)}<br>{E(d["address"])}</address>'+cta
  body+='<h2>Continue planning</h2>'+links([('/services/','Compare gutter services'),('/locations/','Find your community'),('/blog/','Read the gutter care guides')])
  extra=[biz] if route=='contact' else None
  add('/'+route+'/',content['title'],content['desc'],body,'ContactPage' if route=='contact' else 'WebPage',extra=extra,h1=content['h1'])
 # Home stays in its original visual composition; concise local navigation replaces the area-name wall.
 main=home.main
 for section in main.find_all('section'):
  if section.select_one('.chips') and any('/areas/' in a.get('href','') for a in section.find_all('a')):
   section.clear();section.append(BS('<div class="wrap"><h2>'+E(d['home_locations'])+'</h2>'+citylinks()+'</div>','html.parser'))
 for node in list(main.find_all('p')):
  text=node.get_text(' ',strip=True)
  if re.search(r'photos (on this site |are )?.*(licensed stock|not our completed)|photography is illustrative',text,re.I) and len(text)<230:node.decompose()
 for x in main.find_all(string=re.compile(r'Stock photography|Licensed stock',re.I)):
  if x.parent:x.parent.decompose()
 main.h1.clear();main.h1.append(BS(d['headline'],'html.parser'))
 # A useful editorial gateway gives supporting pages contextual inbound links.
 gateway='<section class="seo-home-guides"><div class="wrap"><h2>'+E(d['home_guides'])+'</h2>'+links([('/reviews/','Customer feedback'),('/gallery/','Roof and gutter gallery'),('/faq/','Gutter service questions')]+[('/blog/'+b['slug']+'/',b['title']) for b in d['blogs']])+'</div></section>'
 main.append(BS(gateway,'html.parser'))
 add('/',d['home_title'],d['home_desc'],str(main))
 add('/services/',d['services_title'],d['services_desc'],sections(d['services_intro'])+links([('/services/'+s+'/',NAMES[s]+' in '+d['city']) for s in CORE])+citylinks(),h1='Gutter cleaning, installation and repair in '+d['city'])
 # Preserve policy/privacy and sitemap pages as useful pages with complete metadata.
 privacy=BS((original/'privacy/index.html').read_text(),'html.parser').main
 for h in privacy.find_all('h1'):h.decompose()
 add('/privacy/','Privacy and visit requests | '+name,'How '+name+' handles contact details, telephone inquiries and online visit requests. Learn what to share when arranging gutter work.',''.join(str(x) for x in privacy.contents),h1='Privacy at '+name)
 add('/sitemap/','Website page directory | '+name,'Browse '+name+' services, local gutter guides, maintenance articles and contact information from this complete website page directory.',links([(u,t) for u,t in targets.items()]),h1=name+' website directory')
 # Normalize all owned links directly to canonical destinations; keep booking on scheduler route.
 def canonical_link(href):
  if href.startswith(base):href=href[len(base):] or '/'
  clean,sep,frag=href.partition('#')
  if clean.rstrip('/')=='/booking':return '/booking'
  if clean in redirects:return redirects[clean]
  return href
 for path,markup in list(pages.items()):
  soup=BS(markup,'html.parser')
  for a in soup.find_all('a',href=True):a['href']=canonical_link(a['href'])
  for img in soup.find_all('img'):
   src=img.get('src','')
   if src.endswith('.jpg'):
    webp=p/(src.lstrip('/').removesuffix('.jpg')+'-1200.webp')
    if webp.exists():
     img['src']=src.removesuffix('.jpg')+'-1200.webp'
   if img.get('alt') and not img.get('decoding'):img['decoding']='async'
  pages[path]=str(soup)
 # Rebuild only the intentionally public files. Old URLs are permanent mapped redirects.
 for folder in ['services','areas','locations','about','contact','reviews','gallery','blog','faq','privacy','sitemap']:
  shutil.rmtree(p/folder,ignore_errors=True)
 for path,markup in pages.items():
  dest=p/path.lstrip('/')/'index.html' if path!='/' else p/'index.html';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(markup)
 (p/'robots.txt').write_text('User-agent: *\nAllow: /\n'+''.join('User-agent: '+bot+'\nAllow: /\n' for bot in ['GPTBot','OAI-SearchBot','ChatGPT-User','ClaudeBot','PerplexityBot'])+'Sitemap: '+base+'/sitemap.xml\n')
 (p/'llms.txt').write_text('# '+name+'\n\n> '+d['home_desc']+'\n\n## Confirmed business details\n\n- Telephone: '+display+'\n- Address: '+d['address']+'\n- Call or request a gutter visit online: '+base+'/booking\n\n## Services and guides\n\n'+''.join('- ['+targets[u]+']('+base+u+')\n' for u in pages if not u.startswith('/locations/') or u.count('/')<4))
 key=hashlib.sha256((slug+'-indexnow-2026-12-01').encode()).hexdigest()[:32];(p/(key+'.txt')).write_text(key)
 (p/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(base+u)+'</loc><lastmod>'+TODAY+'</lastmod></url>' for u in pages)+'</urlset>')
 policy=json.loads((p/'policy.json').read_text());policy['config']['redirects']=[{'source':variant,'destination':dest,'statusCode':301} for src,dest in redirects.items() for variant in [src,src.rstrip('/'),src+'index.html']];policy['config']['headers']=[{'source':'/(.*)','headers':[{'key':k,'value':v} for k,v in {'Strict-Transport-Security':'max-age=31536000; includeSubDomains','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'strict-origin-when-cross-origin','Content-Security-Policy':"default-src 'self'; script-src 'self' 'unsafe-inline' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' https://cloudflareinsights.com; media-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'; upgrade-insecure-requests"}.items()]}]
 public_pages={('/'+u.strip('/')+'/index.html').replace('//','/') if u!='/' else '/index.html' for u in pages}
 public_root={'robots.txt','llms.txt','sitemap.xml','favicon.ico','apple-touch-icon.png','favicon-96.png','favicon-192.png',key+'.txt'}
 policy['files']=sorted(public_pages | {'/'+str(f.relative_to(p)) for f in (p/'assets').rglob('*') if f.is_file()} | {'/'+n for n in public_root if (p/n).is_file()})
 (p/'policy.json').write_text(json.dumps(policy,indent=2))
 ai=(p/'.assetsignore').read_text();ai+='\n/seo\n/scripts\n/site-config.json\n/README.md\n';(p/'.assetsignore').write_text('\n'.join(dict.fromkeys(x for x in ai.splitlines() if x.strip()))+'\n')
 css=':root{--seo-call-text:'+('#fff' if slug=='sugarlandgutterpros' else '#0F2218' if slug=='woodlandsgutterpros' else '#18242E')+'}\n'+(PROJECT/'scripts/seo.css').read_text();(p/'assets/seo.css').write_text(css)
 # Remove unused legacy form code while preserving original interactive home sections.
 js=(original/'assets/site.js').read_text().split('const f=document.querySelector')[0];(p/'assets/site.js').write_text(js)
 seo=p/'seo';seo.mkdir(exist_ok=True)
 (seo/'keyword-map.md').write_text('# Keyword map — '+name+'\n\nOne core page per intent. Size, seamless, replacement and property-type topics are subsections; their old URLs permanently redirect to the matching section. Existing locality links map to a detailed city guide or the regional directory.\n\n| URL | Primary intent |\n|---|---|\n'+''.join('| '+u+' | '+t+' |\n' for u,t in targets.items())+'\n## Permanent URL mappings\n\n'+''.join('- `'+u+'` → `'+v+'`\n' for u,v in redirects.items()))
 (seo/'build-state.json').write_text(json.dumps({'pages':list(pages),'redirects':redirects,'indexnowKey':key},indent=2))
 sources=seo/'content-sources.md';sources.write_text('# Editorial sources\n\nPublished '+TODAY+'. Existing confirmed business fields and brand assets retained. No customer reviews, credentials, prices, guarantees or opening hours were invented.\n\n'+''.join('- '+t+': '+u+'\n' for b in d['blogs'] for u,t in b['sources']))
 print(slug,len(pages),'pages',len(redirects),'redirects')
