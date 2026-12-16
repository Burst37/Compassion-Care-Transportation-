"""Writes dist/faq/ and dist/es/faq/ from the privacy page shell. Answers use only owner-confirmed facts
(see dist/server/pamela-prompt.cjs): no prices, hours or plan-specific coverage promises."""
import json, re, pathlib
SITE = 'https://www.compassioncaretransport.com'
PHONE = '<a href="tel:+12145663869">214-566-3869</a>'

EN = ('Questions and answers', 'Answers about cost, insurance, booking, vehicles and wheelchairs for non-emergency medical rides across Dallas–Fort Worth.', [
 ('What is non-emergency medical transportation?', 'Rides to and from medical care for people who are medically stable but cannot drive or use regular transportation, including wheelchair users. It is not an ambulance service. In an emergency, call 911.'),
 ('How much does a ride cost?', 'Cost depends on the trip: distance, the vehicle you need, wait time and whether there is a return ride. Our team confirms the cost with you before the ride is booked. Call ' + PHONE + ' for a quote.'),
 ('Do you accept Medicare, Medicaid or insurance?', 'Medicare, Medicaid, commercial insurance and self-pay are accepted. Our team verifies each rider’s coverage or eligibility before the trip, because what is covered depends on the plan.'),
 ('I have Texas Medicaid. Are there other ways to get a ride?', 'Yes. Texas Medicaid members can also arrange rides through their health plan’s transportation line, or through the state Medical Transportation Program at 877-633-8747 (877-MED-TRIP) if they do not have a health plan.'),
 ('How far ahead should I book?', 'Rides can be requested up to one week ahead. Same-day rides are accepted when a vehicle is available; call ' + PHONE + ' for the fastest answer.'),
 ('What vehicles do you use?', 'Our fleet includes two wheelchair-equipped vans and two vans with a wheelchair lift. Every vehicle has air conditioning and heat.'),
 ('Can you transport a power wheelchair or scooter?', 'Our lift vans are built for power chairs. Tell us about a power chair, scooter, wider chair or a difficult entrance when you request the ride, and the team confirms the right vehicle for that trip. Ask before booking about stretcher or bariatric needs.'),
 ('Can a family member or caregiver ride along?', 'Ask for companion space when you request the ride. The team confirms it for your trip.'),
 ('What should I have ready when I request a ride?', 'The passenger’s name, a callback phone number, pickup and destination addresses, the time you need to arrive, whether you need a return or recurring ride, and any mobility needs such as a wheelchair, walker or steps. Please do not send diagnoses, medical records or insurance numbers through the website.'),
 ('Does sending a request book my ride?', 'No. You get a request number, and an email receipt if you add your email. Our team checks availability and calls you to confirm. Nothing is booked until we confirm.'),
 ('Do you offer recurring rides for dialysis or therapy?', 'Yes. Choose “Recurring schedule” on the request form or tell the team your schedule when you call, and we plan the regular rides with you.'),
 ('Do you handle hospital discharges?', 'Yes, for passengers who are medically stable and cleared for non-emergency transportation. Hospitals and care facilities can use our <a href="/for-facilities/">facility referral form</a>.'),
 ('Where do you provide rides?', 'We are based in Carrollton and serve the Dallas–Fort Worth area. See <a href="/dallas-fort-worth/">cities we serve</a>.'),
])
ES = ('Preguntas y respuestas', 'Respuestas sobre costo, seguro, reservas, vehículos y sillas de ruedas para transporte médico no urgente en Dallas–Fort Worth.', [
 ('¿Qué es el transporte médico no urgente?', 'Viajes de ida y vuelta a citas médicas para personas médicamente estables que no pueden manejar ni usar transporte regular, incluidas personas en silla de ruedas. No es un servicio de ambulancia. En una emergencia, llame al 911.'),
 ('¿Cuánto cuesta un viaje?', 'El costo depende del viaje: la distancia, el vehículo que necesita, el tiempo de espera y si hay viaje de regreso. Nuestro equipo le confirma el costo antes de reservar. Llame al ' + PHONE + ' para una cotización.'),
 ('¿Aceptan Medicare, Medicaid o seguro?', 'Se aceptan Medicare, Medicaid, seguros comerciales y pago propio. Nuestro equipo verifica la cobertura o elegibilidad de cada pasajero antes del viaje, porque lo que se cubre depende del plan.'),
 ('Tengo Medicaid de Texas. ¿Hay otras formas de conseguir un viaje?', 'Sí. Los miembros de Medicaid de Texas también pueden pedir viajes por la línea de transporte de su plan de salud, o por el Programa de Transporte Médico del estado al 877-633-8747 (877-MED-TRIP) si no tienen plan de salud.'),
 ('¿Con cuánta anticipación debo reservar?', 'Puede pedir viajes hasta con una semana de anticipación. Aceptamos viajes el mismo día cuando hay un vehículo disponible; llame al ' + PHONE + ' para la respuesta más rápida.'),
 ('¿Qué vehículos usan?', 'Nuestra flota incluye dos camionetas equipadas para silla de ruedas y dos camionetas con elevador. Todos los vehículos tienen aire acondicionado y calefacción.'),
 ('¿Pueden transportar una silla de ruedas eléctrica o un scooter?', 'Nuestras camionetas con elevador están hechas para sillas eléctricas. Díganos si usa silla eléctrica, scooter, silla más ancha o si la entrada es difícil, y el equipo confirma el vehículo adecuado. Pregunte antes de reservar si necesita camilla o servicio bariátrico.'),
 ('¿Puede acompañarme un familiar o cuidador?', 'Pida espacio para acompañante al solicitar el viaje. El equipo lo confirma para su viaje.'),
 ('¿Qué debo tener listo al pedir un viaje?', 'El nombre del pasajero, un teléfono de contacto, las direcciones de recogida y destino, la hora en que debe llegar, si necesita regreso o viajes recurrentes, y cualquier necesidad de movilidad como silla de ruedas, andadera o escalones. No envíe diagnósticos, expedientes médicos ni números de seguro por el sitio web.'),
 ('¿Enviar una solicitud reserva mi viaje?', 'No. Recibe un número de solicitud, y un recibo por correo si agrega su correo. Nuestro equipo revisa la disponibilidad y le llama para confirmar. Nada queda reservado hasta que confirmemos.'),
 ('¿Ofrecen viajes recurrentes para diálisis o terapia?', 'Sí. Elija “Horario recurrente” en el formulario o díganos su horario cuando llame, y planeamos los viajes regulares con usted.'),
 ('¿Atienden altas de hospital?', 'Sí, para pasajeros médicamente estables y autorizados para transporte no urgente. Hospitales y centros de cuidado pueden usar nuestro <a href="/es/for-facilities/">formulario para centros</a>.'),
 ('¿Dónde ofrecen viajes?', 'Estamos en Carrollton y servimos el área de Dallas–Fort Worth. Vea <a href="/es/dallas-fort-worth/">las ciudades que servimos</a>.'),
])

def build(src, out, path, alt, data):
    title, desc, qa = data
    s = pathlib.Path(src).read_text()
    head, rest = s.split('<main', 1)
    tail = rest.split('</main>', 1)[1]
    old_url = re.search(r'<link rel="canonical" href="([^"]+)"', head).group(1)
    old_title = re.search(r'<title>([^<]*)</title>', head).group(1)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', head).group(1)
    head = head.replace(old_url, SITE + path).replace(old_title, title + ' | Compassion Care Transport').replace(old_desc, desc)
    head = head.replace(re.search(r'Privacy notice|Aviso de privacidad', head).group(0), title) if re.search(r'Privacy notice|Aviso de privacidad', head) else head
    head = re.sub(r'href="/(es/)?privacy/"(?= hreflang)', 'href="' + alt + '"', head)
    head = re.sub(r'(hreflang="[a-z-]+" href=")' + SITE + r'/(es/)?privacy/', lambda m: m.group(1) + SITE + ('/es/faq/' if m.group(2) else '/faq/'), head)
    plain = lambda h: re.sub(r'<[^>]+>', '', h)
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'url': SITE + path,
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in qa]}
    head = head.replace('</head>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>')
    body = '<main id="main" class="container service-page"><h1>' + title + '</h1>\n<p class="lead">' + desc + '</p>\n'
    body += '\n'.join('<section class="trip-checklist"><h2>' + q + '</h2><p>' + a + '</p></section>' for q, a in qa)
    tail = re.sub(r'href="/(es/)?privacy/"(?=[^>]*hreflang)', 'href="' + alt + '"', tail)
    p = pathlib.Path(out); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(head + body + '</main>' + tail)

if __name__ == '__main__':
    build('dist/privacy/index.html', 'dist/faq/index.html', '/faq/', '/es/faq/', EN)
    build('dist/es/privacy/index.html', 'dist/es/faq/index.html', '/es/faq/', '/faq/', ES)
    assert len(EN[2]) == len(ES[2])
