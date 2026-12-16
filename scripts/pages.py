"""Generate city, facility-referral and Spanish pages from the live service-page template.
Run from repo root: python3 scripts/pages.py  (rewrites dist/ pages it owns, sitemap and footer links)."""
import html, json, re
from pathlib import Path

D = Path(__file__).resolve().parent.parent / 'dist'
ORIGIN = 'https://www.compassioncaretransport.com'
tpl = (D / 'services/wheelchair-transportation/index.html').read_text()
HEAD, TAIL = tpl[:tpl.index('<main')], tpl[tpl.index('</main>') + 7:]
home = (D / 'index.html').read_text()
FORM = home[home.index('<section id="request"'):home.index('</section>', home.index('<section id="request"')) + 10]
esc = lambda s: html.escape(s, quote=True)
SERVICES = [('wheelchair-transportation', 'Wheelchair transportation'), ('ambulatory-transportation', 'Ambulatory transportation'),
            ('hospital-discharges', 'Hospital discharges'), ('doctor-appointments', 'Doctor appointments'),
            ('dialysis-transportation', 'Dialysis transportation'), ('rehabilitation-appointments', 'Rehabilitation appointments'),
            ('facility-transportation', 'Assisted living and nursing facility transportation')]

# Facts kept to geography; trips are always confirmed by the team, so no city is promised.
CITIES = [
    # (slug, name, counties, where pickups happen, nearby cities); first county groups the hub list.
    ('dallas', 'Dallas', 'Dallas County', 'the Southwestern Medical District, Uptown, Oak Cliff, Lake Highlands and North Dallas', ['Irving', 'Garland', 'Duncanville']),
    ('irving', 'Irving', 'Dallas County', 'Las Colinas, Valley Ranch and south Irving', ['Dallas', 'Coppell', 'Grand Prairie']),
    ('garland', 'Garland', 'Dallas County', 'Garland along I-635 and the President George Bush Turnpike', ['Rowlett', 'Mesquite', 'Richardson']),
    ('mesquite', 'Mesquite', 'Dallas County', 'Mesquite along I-635, I-30 and US-80', ['Balch Springs', 'Garland', 'Forney']),
    ('grand-prairie', 'Grand Prairie', 'Dallas and Tarrant counties', 'Grand Prairie between Dallas and Arlington along I-20 and I-30', ['Arlington', 'Irving', 'Cedar Hill']),
    ('cedar-hill', 'Cedar Hill', 'Dallas and Ellis counties', 'Cedar Hill along US-67', ['Duncanville', 'DeSoto', 'Grand Prairie']),
    ('duncanville', 'Duncanville', 'Dallas County', 'Duncanville along I-20 and US-67', ['Cedar Hill', 'DeSoto', 'Dallas']),
    ('desoto', 'DeSoto', 'Dallas County', 'DeSoto along I-35E', ['Cedar Hill', 'Lancaster', 'Duncanville']),
    ('lancaster', 'Lancaster', 'Dallas County', 'Lancaster along I-35E and I-20', ['DeSoto', 'Dallas', 'Waxahachie']),
    ('richardson', 'Richardson', 'Dallas and Collin counties', 'Richardson along US-75 and the President George Bush Turnpike', ['Plano', 'Garland', 'Dallas']),
    ('carrollton', 'Carrollton', 'Dallas, Denton and Collin counties', 'Carrollton along I-35E and the President George Bush Turnpike', ['Farmers Branch', 'Coppell', 'Lewisville']),
    ('farmers-branch', 'Farmers Branch', 'Dallas County', 'Farmers Branch along I-635 and I-35E', ['Carrollton', 'Dallas', 'Irving']),
    ('coppell', 'Coppell', 'Dallas and Denton counties', 'Coppell near SH-121 and I-635', ['Irving', 'Carrollton', 'Grapevine']),
    ('rowlett', 'Rowlett', 'Dallas and Rockwall counties', 'Rowlett along the President George Bush Turnpike and I-30', ['Garland', 'Rockwall', 'Wylie']),
    ('balch-springs', 'Balch Springs', 'Dallas County', 'Balch Springs along I-635 and I-20', ['Mesquite', 'Dallas']),
    ('fort-worth', 'Fort Worth', 'Tarrant County', 'the Fort Worth Medical District near downtown, the Near Southside, Alliance and west Fort Worth', ['Arlington', 'Haltom City', 'Burleson']),
    ('arlington', 'Arlington', 'Tarrant County', 'central and south Arlington, the entertainment district and the I-20 corridor', ['Grand Prairie', 'Mansfield', 'Fort Worth']),
    ('mansfield', 'Mansfield', 'Tarrant, Johnson and Ellis counties', 'Mansfield along US-287', ['Arlington', 'Burleson', 'Grand Prairie']),
    ('euless', 'Euless', 'Tarrant County', 'Euless along SH-183 and SH-121', ['Bedford', 'Grapevine', 'Hurst']),
    ('bedford', 'Bedford', 'Tarrant County', 'Bedford along SH-183', ['Euless', 'Hurst', 'North Richland Hills']),
    ('hurst', 'Hurst', 'Tarrant County', 'Hurst along SH-183 and I-820', ['Bedford', 'Euless', 'North Richland Hills']),
    ('north-richland-hills', 'North Richland Hills', 'Tarrant County', 'North Richland Hills along I-820', ['Haltom City', 'Hurst', 'Keller']),
    ('haltom-city', 'Haltom City', 'Tarrant County', 'Haltom City along I-820', ['Fort Worth', 'North Richland Hills']),
    ('grapevine', 'Grapevine', 'Tarrant County', 'Grapevine along SH-114 and SH-121', ['Southlake', 'Coppell', 'Euless']),
    ('southlake', 'Southlake', 'Tarrant County', 'Southlake along SH-114', ['Grapevine', 'Keller']),
    ('keller', 'Keller', 'Tarrant County', 'Keller along US-377', ['North Richland Hills', 'Southlake', 'Fort Worth']),
    ('plano', 'Plano', 'Collin County', 'east, west and Legacy-area Plano along the Dallas North Tollway and US-75', ['Richardson', 'Allen', 'Frisco']),
    ('frisco', 'Frisco', 'Collin and Denton counties', 'Frisco along the Dallas North Tollway and SH-121', ['Plano', 'The Colony', 'Little Elm']),
    ('mckinney', 'McKinney', 'Collin County', 'historic downtown McKinney and the US-75 and SH-121 corridors', ['Allen', 'Frisco', 'Plano']),
    ('allen', 'Allen', 'Collin County', 'Allen along US-75', ['Plano', 'McKinney', 'Wylie']),
    ('wylie', 'Wylie', 'Collin County', 'Wylie along SH-78', ['Allen', 'Rowlett', 'Garland']),
    ('denton', 'Denton', 'Denton County', 'Denton along I-35E, I-35W and US-380', ['Lewisville', 'Little Elm', 'Flower Mound']),
    ('lewisville', 'Lewisville', 'Denton County', 'Lewisville along I-35E', ['Flower Mound', 'Carrollton', 'The Colony']),
    ('flower-mound', 'Flower Mound', 'Denton County', 'Flower Mound along FM 2499', ['Lewisville', 'Grapevine', 'Coppell']),
    ('the-colony', 'The Colony', 'Denton County', 'The Colony along SH-121', ['Frisco', 'Lewisville', 'Little Elm']),
    ('little-elm', 'Little Elm', 'Denton County', 'Little Elm along US-380', ['Frisco', 'The Colony', 'Denton']),
    ('waxahachie', 'Waxahachie', 'Ellis County', 'Waxahachie along I-35E and US-287', ['Lancaster', 'DeSoto', 'Cedar Hill']),
    ('rockwall', 'Rockwall', 'Rockwall County', 'Rockwall along I-30', ['Rowlett', 'Forney', 'Garland']),
    ('forney', 'Forney', 'Kaufman County', 'Forney along US-80', ['Mesquite', 'Rockwall']),
    ('burleson', 'Burleson', 'Johnson and Tarrant counties', 'Burleson along I-35W', ['Fort Worth', 'Mansfield', 'Cleburne']),
    ('cleburne', 'Cleburne', 'Johnson County', 'Cleburne along US-67', ['Burleson', 'Mansfield']),
    ('weatherford', 'Weatherford', 'Parker County', 'Weatherford along I-20', ['Fort Worth']),
]
slug = lambda name: next(c[0] for c in CITIES if c[1] == name)


def page(path, title, desc, main, schema, lang='en'):
    h = HEAD
    for old, new in [(r'<title>.*?</title>', f'<title>{esc(title)}</title>'),
                     (r'(<meta name="description" content=")[^"]*', esc(desc)),
                     (r'(<meta property="og:title" content=")[^"]*', esc(title)),
                     (r'(<meta property="og:description" content=")[^"]*', esc(desc)),
                     (r'(<link rel="canonical" href=")[^"]*', ORIGIN + path),
                     (r'(<meta property="og:url" content=")[^"]*', ORIGIN + path),
                     (r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(schema).replace('<', '\\u003c') + '</script>')]:
        h = re.sub(old, lambda m, n=new: (m.group(1) if m.re.groups else '') + n, h, count=1, flags=re.S)
    if lang == 'es':
        h = h.replace('<html lang="en">', '<html lang="es">').replace('content="en_US"', 'content="es_US"')
    h = h.replace('<link rel="canonical"', f'<link rel="alternate" hreflang="{lang}" href="{ORIGIN}{path}"><link rel="canonical"', 1)
    out = D / path.strip('/') / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h + main + '</main>' + TAIL)
    return path


def crumbs(*items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': ORIGIN + p} for i, (n, p) in enumerate(items)]}


ORG = {'@type': ['MedicalBusiness', 'LocalBusiness'], '@id': ORIGIN + '/#organization', 'name': 'Compassion Care Transport', 'telephone': '+1-214-566-3869', 'url': ORIGIN + '/'}
urls = []

for key, name, county, areas, near in CITIES:
    path = f'/dallas-fort-worth/{key}/'
    links = ''.join(f'<li><a href="/services/{s}/">{t} in {name}</a></li>' for s, t in SERVICES)
    nearby = ', '.join(f'<a href="/dallas-fort-worth/{slug(n)}/">{n}</a>' for n in near)
    main = (f'<main id="main" class="container service-page"><nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/dallas-fort-worth/">Service area</a></nav>'
            f'<h1>Non-emergency medical transportation in {name}</h1>'
            f'<p class="lead">Wheelchair and ambulatory rides from {name} homes to hospitals, clinics, dialysis centers and care facilities. Serving {name} in {county}. Call <a href="tel:+12145663869">214-566-3869</a>.</p>'
            f'<section><h2>Rides across {name}</h2><p>Compassion Care Transport plans non-emergency trips for passengers in {areas}. Pickups and drop-offs can be at a home, hospital, clinic, doctor’s office, nursing home or assisted living community. Share both addresses and the team will confirm availability, vehicle suitability and assistance for your trip.</p></section>'
            f'<section class="trip-checklist"><h2>Transportation for {name} passengers</h2><ul>{links}</ul></section>'
            f'<section><h2>Recurring and return rides</h2><p>Dialysis, therapy and follow-up visits often repeat each week. Ask about a recurring schedule and a return ride when you request your first trip, so the team can plan the full journey.</p></section>'
            f'<section><h2>Not an emergency service</h2><p>For chest pain, trouble breathing, a fall with injury or any emergency, call 911. Compassion Care provides scheduled, non-emergency transportation only.</p></section>'
            f'<p>Also serving nearby {nearby}.</p>{FORM}')
    schema = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Service', 'name': f'Non-emergency medical transportation in {name}', 'serviceType': 'Non-emergency medical transportation',
         'provider': ORG, 'areaServed': {'@type': 'City', 'name': f'{name}, Texas'}},
        crumbs(('Home', '/'), ('Service area', '/dallas-fort-worth/'), (name, path))]}
    urls.append(page(path, f'Medical Transportation in {name}, TX | Compassion Care',
                     f'Non-emergency wheelchair and ambulatory transportation in {name}, TX for appointments, dialysis and hospital discharge. Call 214-566-3869.', main, schema))

groups = {}
for c in CITIES:
    groups.setdefault(c[2].split(' and ')[0].split(',')[0].replace(' counties', '').replace(' County', '') + ' County', []).append(c)
hub = ''.join(f'<section class="trip-checklist"><h2>{g}</h2><ul>' + ''.join(f'<li><a href="/dallas-fort-worth/{c[0]}/">{c[1]}</a></li>' for c in cs) + '</ul></section>' for g, cs in groups.items())
urls.append(page('/dallas-fort-worth/', 'Dallas–Fort Worth Service Area | Compassion Care Transport',
                 'Cities served by Compassion Care non-emergency medical transportation across Dallas–Fort Worth. Call 214-566-3869 to confirm your pickup.',
                 '<main id="main" class="container service-page"><nav aria-label="Breadcrumb"><a href="/">Home</a> / Service area</nav>'
                 '<h1>Medical transportation across Dallas–Fort Worth</h1><p class="lead">Non-emergency wheelchair and ambulatory rides in these communities and the areas around them. Don’t see your city? Call 214-566-3869; the team reviews every pickup.</p>'
                 f'{hub}{FORM}',
                 {'@context': 'https://schema.org', '@graph': [{**ORG, 'areaServed': [{'@type': 'City', 'name': c[1] + ', Texas'} for c in CITIES]}, crumbs(('Home', '/'), ('Service area', '/dallas-fort-worth/'))]}))

# Facility referral page: same form plus facility and role, so staff referrals are flagged in the email.
ref_form = FORM.replace('<h2>Let’s plan<br>your ride.</h2><p>Start with the trip details.</p>', '<h2>Refer a<br>patient ride.</h2><p>For discharge planners, case managers and facility staff.</p>') \
    .replace('<label for="passenger-name">Your name</label>', '<label for="passenger-name">Passenger name</label>') \
    .replace('<label for="service">', '<div class="form-pair"><div><label for="facility">Facility or practice</label><input id="facility" name="facility" autocomplete="organization" required></div><div><label for="role">Your role</label><input id="role" name="role" placeholder="Discharge planner, case manager…"></div></div><label for="service">', 1) \
    .replace('<option>Hospital discharges</option>', '<option selected>Hospital discharges</option>')
urls.append(page('/for-facilities/', 'Patient Transportation for Hospitals & Facilities | Compassion Care',
                 'Hospital discharge, dialysis and facility transportation referrals in Dallas–Fort Worth. Discharge planners and case managers: refer a ride or call 214-566-3869.',
                 '<main id="main" class="container service-page"><nav aria-label="Breadcrumb"><a href="/">Home</a> / For facilities</nav>'
                 '<h1>A transportation partner for your patients and residents</h1><p class="lead">Discharge planners, case managers, social workers and facility coordinators can refer non-emergency rides in one step.</p>'
                 '<section><h2>What we handle</h2><ul><li>Hospital discharges home or to a care facility</li><li>Recurring dialysis and therapy schedules</li><li>Doctor and specialist appointments for residents</li><li>Wheelchair and ambulatory passengers</li></ul></section>'
                 '<section><h2>How referrals work</h2><p>Send the passenger’s trip details below or call 214-566-3869. The team reviews mobility needs, vehicle suitability and timing, then confirms directly with you. Please leave out diagnoses, medical records and insurance numbers.</p></section>'
                 '<section><h2>Standing schedules</h2><p>For residents with weekly dialysis or therapy, ask about a recurring schedule so each trip doesn’t need a new request.</p></section>'
                 + ref_form,
                 {'@context': 'https://schema.org', '@graph': [{'@type': 'Service', 'name': 'Facility and discharge transportation referrals', 'provider': ORG, 'audience': {'@type': 'Audience', 'audienceType': 'Hospitals, dialysis centers and senior living facilities'}, 'areaServed': {'@type': 'Place', 'name': 'Dallas–Fort Worth, Texas'}}, crumbs(('Home', '/'), ('For facilities', '/for-facilities/'))]}))

# Spanish landing page. Option values stay English so the team's email reads consistently.
es_form = FORM
for en, es in [('<h2>Let’s plan<br>your ride.</h2>', '<h2>Planeemos<br>su viaje.</h2>'), ('<p>Start with the trip details.</p>', '<p>Empiece con los detalles del viaje.</p>'),
               ('Send your details to our team or call 214-566-3869. Transportation is confirmed directly by the team.', 'Envíe sus datos a nuestro equipo o llame al 214-566-3869. El viaje lo confirma directamente el equipo.'),
               ('>Your name<', '>Su nombre<'), ('>Contact phone<', '>Teléfono de contacto<'), ('>Email for your receipt (optional)<', '>Correo para su recibo (opcional)<'), ('>Transportation service<', '>Servicio de transporte<'),
               ('>Pickup address<', '>Dirección de recogida<'), ('>Destination<', '>Destino<'), ('>Required arrival<', '>Hora de llegada<'), ('>Return journey<', '>Viaje de regreso<'),
               ('>Mobility and access needs<', '>Necesidades de movilidad y acceso<'),
               ('Walking aids, wheelchair type or pickup access. Please leave out medical records.', 'Andadera, tipo de silla de ruedas o acceso. Por favor no incluya expedientes médicos.'),
               ('>Send ride request<', '>Enviar solicitud<'), ('>Email this request<', '>Enviar por correo<'), ('>Call 214-566-3869<', '>Llamar al 214-566-3869<')]:
    es_form = es_form.replace(en, es)
for en, es in [('Ambulatory transportation', 'Transporte ambulatorio'), ('Wheelchair transportation', 'Transporte en silla de ruedas'), ('Hospital discharges', 'Altas hospitalarias'),
               ('Doctor appointments', 'Citas médicas'), ('Dialysis transportation', 'Transporte a diálisis'), ('Rehabilitation appointments', 'Citas de rehabilitación'),
               ('Assisted living and nursing facility transportation', 'Transporte para residencias y asilos'), ('One way', 'Solo ida'), ('Return ride needed', 'Ida y vuelta'), ('Recurring schedule', 'Horario recurrente')]:
    es_form = es_form.replace(f'<option>{en}</option>', f'<option value="{en}">{es}</option>')
urls.append(page('/es/', 'Transporte Médico No Urgente en Dallas–Fort Worth | Compassion Care',
                 'Transporte médico no urgente en Dallas–Fort Worth: silla de ruedas, citas médicas, diálisis y altas hospitalarias. Llame al 214-566-3869.',
                 '<main id="main" class="container service-page"><nav aria-label="Breadcrumb"><a href="/">English</a> / Español</nav>'
                 '<h1>Transporte médico no urgente</h1><p class="lead">Viajes en silla de ruedas y ambulatorios a hospitales, clínicas, diálisis y centros de cuidado. Llame al <a href="tel:+12145663869">214-566-3869</a>.</p>'
                 '<section class="trip-checklist" id="servicios"><h2>Nuestros servicios</h2><ul>'
                 '<li><a href="/es/services/wheelchair-transportation/">Transporte en silla de ruedas</a></li><li><a href="/es/services/ambulatory-transportation/">Transporte ambulatorio (con bastón o andadera)</a></li>'
                 '<li><a href="/es/services/hospital-discharges/">Altas hospitalarias</a></li><li><a href="/es/services/doctor-appointments/">Citas médicas y de especialistas</a></li>'
                 '<li><a href="/es/services/dialysis-transportation/">Diálisis y viajes recurrentes</a></li><li><a href="/es/services/rehabilitation-appointments/">Rehabilitación y terapia</a></li>'
                 '<li><a href="/es/services/facility-transportation/">Residencias y asilos</a></li></ul></section>'
                 '<section><h2>Dónde trabajamos</h2><p>Atendemos todo Dallas–Fort Worth. Vea las <a href="/es/dallas-fort-worth/">ciudades que atendemos</a>. ¿Trabaja en un hospital o centro de cuidado? Vea la <a href="/es/for-facilities/">página para hospitales y centros</a>.</p></section>'
                 '<section><h2>Cómo pedir un viaje</h2><p>Envíe los detalles abajo o llame. El equipo revisa la movilidad, el vehículo y la disponibilidad, y le confirma directamente. Una solicitud no confirma el viaje hasta que el equipo responda.</p></section>'
                 '<section><h2>No es un servicio de emergencia</h2><p>Para dolor de pecho, dificultad para respirar o cualquier emergencia, llame al 911.</p></section>' + es_form,
                 {'@context': 'https://schema.org', '@graph': [{**ORG, 'areaServed': {'@type': 'Place', 'name': 'Dallas–Fort Worth, Texas'}, 'knowsLanguage': ['en', 'es']}]}, lang='es'))

# Sitemap: keep existing URLs, add ours.
sm = D / 'sitemap.xml'
locs = re.findall(r'<loc>(.*?)</loc>', sm.read_text())
locs += [ORIGIN + u for u in urls if ORIGIN + u not in locs]
sm.write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{l}</loc></url>' for l in locs) + '</urlset>')

# Footer links on every page (idempotent).
LINKS = '<a href="/dallas-fort-worth/">Cities we serve</a><a href="/for-facilities/">For hospitals &amp; facilities</a><a href="/es/" hreflang="es">Español</a>'
for f in D.rglob('index.html'):
    t = f.read_text()
    if 'Cities we serve</a>' not in t and 'Ciudades que atendemos</a>' not in t:
        t = t.replace('<a href="/#request">Plan a ride request</a></div>', '<a href="/#request">Plan a ride request</a>' + LINKS + '</div>', 1)
        f.write_text(t)
print(len(urls), 'pages;', len(locs), 'sitemap urls')
