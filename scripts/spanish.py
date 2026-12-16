"""Build the Spanish site under dist/es/ from the English pages, and link every page to its other-language twin.
Run from repo root after scripts/pages.py:  python3 scripts/spanish.py   (idempotent; rewrites the es pages it owns).
Wording for medical, insurance and privacy text should be reviewed by a native Spanish speaker before relying on it."""
import ast, html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'dist'
ORIGIN = 'https://www.compassioncaretransport.com'
esc = lambda s: html.escape(s, quote=True)

SERVICES = ['wheelchair-transportation', 'ambulatory-transportation', 'hospital-discharges', 'doctor-appointments',
            'dialysis-transportation', 'rehabilitation-appointments', 'facility-transportation']
PAGES = ['/services/' + s + '/' for s in SERVICES] + ['/for-facilities/', '/privacy/', '/accessibility/']

# Header, footer, Pamela panel and request form: shared by every page.
CHROME = [
    ('>Skip to content<', '>Saltar al contenido<'),
    ('>Explore <span', '>Menú <span'), ('aria-label="Main navigation"', 'aria-label="Navegación principal"'),
    ('>Request a ride</a>', '>Solicitar un viaje</a>'),
    ('<span>Ride assistance</span>', '<span>Asistencia de viajes</span>'), ('aria-label="Close ride assistance"', 'aria-label="Cerrar asistencia de viajes"'),
    ('alt="Compassion Care virtual receptionist in a company polo"', 'alt="Recepcionista virtual de Compassion Care con polo de la empresa"'),
    ('>Let’s get you there.<', '>Le llevamos a su destino.<'), ('>Start voice conversation<', '>Iniciar conversación por voz<'), ('>Stop speaking<', '>Dejar de hablar<'),
    ('>Ask about mobility, appointments, discharge or recurring rides.<', '>Pregunte por movilidad, citas, altas hospitalarias o viajes recurrentes.<'),
    ('>Ask about transportation<', '>Pregunte sobre el transporte<'), ('placeholder="Wheelchair rides, recurring visits…"', 'placeholder="Silla de ruedas, viajes recurrentes…"'),
    ('class="button">Ask<', 'class="button">Preguntar<'),
    ('data-question="What is wheelchair transportation?">Wheelchair rides<', 'data-question="¿Qué es el transporte en silla de ruedas?">Silla de ruedas<'),
    ('data-question="How do I arrange a hospital discharge ride?">Hospital discharge<', 'data-question="¿Cómo organizo un viaje de alta hospitalaria?">Alta hospitalaria<'),
    ('data-question="How do recurring dialysis rides work?">Dialysis trips<', 'data-question="¿Cómo funcionan los viajes recurrentes a diálisis?">Viajes a diálisis<'),
    ('>Read service details<', '>Ver detalles del servicio<'), ('>Plan a ride request<', '>Solicitar un viaje<'),
    ('>Call 214-566-3869<', '>Llamar al 214-566-3869<'), ('>Find the right service<', '>Encontrar el servicio adecuado<'),
    ('>Your voice and questions are processed by our AI voice providers. Please do not share medical records or insurance IDs. Ride requests are confirmed directly by our team.<',
     '>Su voz y sus preguntas las procesan nuestros proveedores de voz con IA. Por favor no comparta expedientes médicos ni números de seguro. Nuestro equipo confirma directamente cada solicitud de viaje.<'),
    ('>Compassion in<br>Every Ride.<br><span>Care in Every Mile.<', '>Compasión en<br>cada viaje.<br><span>Cuidado en cada milla.<'),
    ('>Dallas–Fort Worth service area<', '>Área de servicio: Dallas–Fort Worth<'), ('>Explore transportation<', '>Servicios de transporte<'),
    ('>Cities we serve<', '>Ciudades que atendemos<'), ('>For hospitals &amp; facilities<', '>Para hospitales y centros<'),
    ('>Privacy<', '>Privacidad<'), ('>Accessibility<', '>Accesibilidad<'),
    ('>Illustrative AI-created service scenes. Operating area, availability and assistance arrangements must be confirmed with the team. Non-emergency transportation.<',
     '>Escenas ilustrativas creadas con IA. El equipo debe confirmar el área de servicio, la disponibilidad y la asistencia. Transporte no urgente.<'),
    # Request form (same wording as the Spanish landing page in pages.py).
    ('<h2>Let’s plan<br>your ride.</h2>', '<h2>Planeemos<br>su viaje.</h2>'), ('<p>Start with the trip details.</p>', '<p>Empiece con los detalles del viaje.</p>'),
    ('<h2>Refer a<br>patient ride.</h2>', '<h2>Solicite el viaje<br>de un paciente.</h2>'),
    ('<p>For discharge planners, case managers and facility staff.</p>', '<p>Para planificadores de alta, administradores de casos y personal de centros.</p>'),
    ('Send your details to our team or call 214-566-3869. Transportation is confirmed directly by the team.', 'Envíe sus datos a nuestro equipo o llame al 214-566-3869. El viaje lo confirma directamente el equipo.'),
    ('>Your name<', '>Su nombre<'), ('>Passenger name<', '>Nombre del pasajero<'), ('>Contact phone<', '>Teléfono de contacto<'), ('>Email for your receipt (optional)<', '>Correo para su recibo (opcional)<'),
    ('>Facility or practice<', '>Centro o consultorio<'), ('>Your role<', '>Su cargo<'), ('placeholder="Discharge planner, case manager…"', 'placeholder="Planificador de alta, administrador de casos…"'),
    ('>Transportation service<', '>Servicio de transporte<'), ('>Pickup address<', '>Dirección de recogida<'), ('>Destination<', '>Destino<'),
    ('>Required arrival<', '>Hora de llegada<'), ('>Return journey<', '>Viaje de regreso<'), ('>Mobility and access needs<', '>Necesidades de movilidad y acceso<'),
    ('Walking aids, wheelchair type or pickup access. Please leave out medical records.', 'Andadera, tipo de silla de ruedas o acceso. Por favor no incluya expedientes médicos.'),
    ('>Send ride request<', '>Enviar solicitud<'), ('>Email this request<', '>Enviar por correo<'),
]
# Select options keep their English value so the team's email reads the same in both languages.
OPTIONS = [('Ambulatory transportation', 'Transporte ambulatorio'), ('Wheelchair transportation', 'Transporte en silla de ruedas'), ('Hospital discharges', 'Altas hospitalarias'),
           ('Doctor appointments', 'Citas médicas'), ('Dialysis transportation', 'Transporte a diálisis'), ('Rehabilitation appointments', 'Citas de rehabilitación'),
           ('Assisted living and nursing facility transportation', 'Transporte para residencias y asilos'), ('One way', 'Solo ida'), ('Return ride needed', 'Ida y vuelta'), ('Recurring schedule', 'Horario recurrente')]

NAV_ES = ('<nav id="main-navigation" aria-label="Navegación principal"><a href="/es/#servicios">Servicios</a><a href="/es/dallas-fort-worth/">Área de servicio</a>'
          '<a href="/es/for-facilities/">Para hospitales y centros</a><a href="/es/privacy/">Privacidad</a></nav>')

# Page titles and descriptions.
META = {
    '/services/wheelchair-transportation/': ('Transporte en Silla de Ruedas en DFW | Compassion Care', 'Planee transporte en silla de ruedas en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/services/ambulatory-transportation/': ('Transporte Ambulatorio en DFW | Compassion Care', 'Planee transporte ambulatorio en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/services/hospital-discharges/': ('Viajes de Alta Hospitalaria en DFW | Compassion Care', 'Planee el viaje de alta hospitalaria en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/services/doctor-appointments/': ('Viajes a Citas Médicas en DFW | Compassion Care', 'Planee viajes a citas médicas en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/services/dialysis-transportation/': ('Transporte a Diálisis en DFW | Compassion Care', 'Planee transporte a diálisis en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/services/rehabilitation-appointments/': ('Viajes a Rehabilitación en DFW | Compassion Care', 'Planee viajes a citas de rehabilitación en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/services/facility-transportation/': ('Transporte para Residencias y Asilos en DFW | Compassion Care', 'Planee transporte para residencias y asilos en Dallas–Fort Worth con Compassion Care. Hable de la recogida, el acceso y el regreso: 214-566-3869.'),
    '/for-facilities/': ('Transporte de Pacientes para Hospitales y Centros | Compassion Care', 'Solicitudes de transporte para altas hospitalarias, diálisis y centros de cuidado en Dallas–Fort Worth. Planificadores de alta y administradores de casos: solicite un viaje o llame al 214-566-3869.'),
    '/privacy/': ('Aviso de Privacidad | Compassion Care Transport', 'Cómo maneja Compassion Care Transport la información que usted comparte en solicitudes de viaje, llamadas y conversaciones con Pamela.'),
    '/accessibility/': ('Accesibilidad | Compassion Care Transport', 'Nuestro compromiso con un sitio web accesible, lo que hemos hecho y cómo contactarnos si algo es difícil de usar.'),
}

# Body text of the service guides, facility page, privacy and accessibility pages. Keys are exact English text nodes.
TEXT = {
    # shared service-page pieces
    'Home': 'Inicio', '/ For facilities': '/ Para hospitales y centros', 'Transportation': 'Servicios',
    'Planning your trip': 'Cómo planear su viaje', 'Who this is for': 'Para quién es', 'How the journey is planned': 'Cómo se planea el viaje',
    'What we plan with you': 'Lo que planeamos con usted', 'Have these details ready': 'Tenga listos estos datos', 'Questions about this service': 'Preguntas sobre este servicio',
    'Our team confirms pickup timing, vehicle suitability, assistance and return arrangements before accepting a ride.': 'Nuestro equipo confirma la hora de recogida, el vehículo adecuado, la asistencia y el regreso antes de aceptar un viaje.',
    'Details to have ready': 'Datos que debe tener listos', 'How to arrange a ride': 'Cómo pedir un viaje',
    'Request this service': 'Solicitar este servicio', 'Explore all services': 'Ver todos los servicios',
    # ambulatory
    'Ambulatory transportation': 'Transporte ambulatorio',
    'Transportation for passengers who walk independently or use a cane or walker.': 'Transporte para pasajeros que caminan por su cuenta o usan bastón o andadera.',
    'Share any walking aids, steps or boarding assistance needs when requesting a ride. The team can then confirm whether the vehicle and available support fit your trip.': 'Al pedir el viaje, cuéntenos si usa bastón o andadera, si hay escalones o si necesita ayuda para subir. Así el equipo puede confirmar si el vehículo y la ayuda disponible son adecuados para su viaje.',
    'Can I travel with a cane or walker?': '¿Puedo viajar con bastón o andadera?',
    'Tell the team which mobility aid you use and what assistance you need so they can confirm a suitable ride.': 'Dígale al equipo qué apoyo de movilidad usa y qué ayuda necesita para que pueda confirmar un viaje adecuado.',
    'For passengers who can travel seated and walk independently or with a cane, walker or agreed assistance.': 'Para pasajeros que pueden viajar sentados y caminar por su cuenta o con bastón, andadera o la ayuda acordada.',
    'Ambulatory describes the passenger’s mobility, rather than the reason for the appointment. Planning focuses on getting to the vehicle, boarding, storing walking aids and reaching the destination entrance. Tell us about the help you actually need so the team can check that the trip is suitable.': '“Ambulatorio” describe la movilidad del pasajero, no el motivo de la cita. La planificación se enfoca en llegar al vehículo, subir, guardar el bastón o la andadera y llegar a la entrada del destino. Cuéntenos la ayuda que realmente necesita para que el equipo verifique que el viaje es adecuado.',
    'A planned pickup and destination': 'Una recogida y un destino planeados', 'Review of walking aids and boarding needs': 'Revisión de apoyos para caminar y necesidades para subir',
    'Arrival timing and any return-trip request': 'Hora de llegada y solicitud de regreso, si la hay',
    'Cane, walker or other walking aid': 'Bastón, andadera u otro apoyo para caminar', 'Steps, uneven paths and entrance access': 'Escalones, caminos irregulares y acceso a la entrada',
    'Required arrival time and return plan': 'Hora de llegada y plan de regreso',
    'Is ambulatory transportation the same as wheelchair transportation?': '¿El transporte ambulatorio es lo mismo que el transporte en silla de ruedas?',
    'No. Ambulatory transport is planned for someone who can walk and board with the agreed assistance. A passenger who needs to remain in a wheelchair requires a different vehicle arrangement.': 'No. El transporte ambulatorio es para alguien que puede caminar y subir con la ayuda acordada. Un pasajero que necesita permanecer en su silla de ruedas requiere otro tipo de vehículo.',
    'Will someone help me inside the building?': '¿Alguien me ayudará dentro del edificio?',
    'Describe the assistance you need at both ends. Curbside, doorway and inside-building support are different arrangements; the team must confirm which help is available.': 'Describa la ayuda que necesita en la recogida y en el destino. La ayuda en la banqueta, en la puerta o dentro del edificio son servicios distintos; el equipo debe confirmar qué ayuda está disponible.',
    'Walking aids and boarding assistance': 'Apoyos para caminar y ayuda para subir', 'Steps or access at each address': 'Escalones o acceso en cada dirección',
    'Required arrival and return arrangements': 'Hora de llegada y plan de regreso',
    'Choose ambulatory transportation and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija transporte ambulatorio y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # dialysis
    'Dialysis transportation': 'Transporte a diálisis',
    'Transportation requests for dialysis visits, including recurring appointment schedules.': 'Solicitudes de transporte a diálisis, incluidos horarios de citas recurrentes.',
    'Share treatment days, arrival times and expected return arrangements. Each recurring schedule needs team confirmation; changes in appointment times or assistance needs should be communicated.': 'Comparta los días de tratamiento, las horas de llegada y el plan de regreso. Cada horario recurrente necesita la confirmación del equipo; avise de cualquier cambio en el horario de las citas o en la ayuda que necesita.',
    'Can I request recurring dialysis rides?': '¿Puedo pedir viajes recurrentes a diálisis?',
    'Yes. Provide your appointment pattern and transportation requirements so the team can review a recurring schedule and confirm availability.': 'Sí. Indique su horario de citas y lo que necesita para el transporte, para que el equipo revise un horario recurrente y confirme la disponibilidad.',
    'For trips to dialysis appointments, including requests for a repeated schedule.': 'Para viajes a citas de diálisis, incluidas solicitudes de un horario fijo.',
    'Dialysis transportation planning centers on a dependable appointment pattern and clear return arrangements. Share treatment days, required arrival and the center’s expected finish time. Tell the team about mobility or assistance needs for both legs, and report schedule changes promptly. Recurring rides still require confirmation of availability.': 'El transporte a diálisis se planea en torno a un horario de citas fijo y un regreso claro. Comparta los días de tratamiento, la hora de llegada y la hora en que el centro espera terminar. Cuéntele al equipo sus necesidades de movilidad o ayuda para la ida y el regreso, y avise pronto de cualquier cambio de horario. Los viajes recurrentes también necesitan confirmación de disponibilidad.',
    'Review of repeated appointment dates': 'Revisión de las fechas de citas recurrentes', 'Coordination of outward and return journeys': 'Coordinación de la ida y el regreso',
    'Updates when timing or mobility needs change': 'Cambios cuando varía el horario o la movilidad',
    'Treatment days and required arrival times': 'Días de tratamiento y horas de llegada', 'Dialysis-center contact and entrance': 'Contacto y entrada del centro de diálisis',
    'Expected finish time and return contact': 'Hora estimada de salida y contacto para el regreso',
    'Can the same weekly schedule be requested?': '¿Se puede pedir el mismo horario cada semana?',
    'Yes. Share the full appointment pattern and assistance needs. The team must review the dates and confirm transportation; a recurring request does not reserve an unconfirmed vehicle.': 'Sí. Comparta su horario completo de citas y la ayuda que necesita. El equipo debe revisar las fechas y confirmar el transporte; una solicitud recurrente no reserva un vehículo sin confirmación.',
    'What if treatment finishes late?': '¿Qué pasa si el tratamiento termina tarde?',
    'Notify the transportation team as soon as the timing changes. Agree in advance who will call when the passenger is ready and how the return will be coordinated.': 'Avise al equipo de transporte en cuanto cambie el horario. Acuerden de antemano quién llamará cuando el pasajero esté listo y cómo se coordinará el regreso.',
    'Expected return arrangements': 'Plan de regreso', 'Changes in mobility or recurring schedule': 'Cambios en la movilidad o en el horario recurrente',
    'Choose dialysis transportation and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija transporte a diálisis y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # doctor appointments
    'Doctor appointments': 'Citas médicas',
    'Non-emergency rides to scheduled medical visits and outpatient appointments.': 'Viajes no urgentes a consultas médicas programadas y citas ambulatorias.',
    'Provide the time you need to arrive, not just the appointment start time. Discuss return transportation and any companion or mobility needs when requesting your trip.': 'Indique la hora a la que necesita llegar, no solo la hora de la cita. Al pedir el viaje, hable del regreso y de cualquier acompañante o necesidad de movilidad.',
    'What time should I request pickup?': '¿A qué hora debo pedir la recogida?',
    'Share your required arrival time and both addresses. The team can review travel time and boarding needs before confirming pickup.': 'Comparta la hora a la que debe llegar y las dos direcciones. El equipo revisará el tiempo de viaje y las necesidades para subir antes de confirmar la recogida.',
    'For a scheduled, non-emergency medical or outpatient visit when a passenger needs transportation assistance.': 'Para una consulta médica o ambulatoria programada y no urgente, cuando el pasajero necesita ayuda con el transporte.',
    'A successful appointment trip starts with the clinic’s required arrival time, which may be earlier than the appointment itself. Provide the correct building and entrance, boarding needs and whether someone will accompany the passenger. Discuss the return separately, especially when the length of the appointment is uncertain.': 'Un buen viaje a una cita empieza por la hora de llegada que pide la clínica, que puede ser antes que la cita misma. Indique el edificio y la entrada correctos, las necesidades para subir y si alguien acompañará al pasajero. Hable del regreso por separado, sobre todo si no sabe cuánto durará la cita.',
    'Planning around the required arrival time': 'Planificación según la hora de llegada', 'Review of clinic access and mobility needs': 'Revisión del acceso a la clínica y de la movilidad',
    'One-way or requested return coordination': 'Solo ida o coordinación del regreso', 'Clinic name, address and entrance': 'Nombre, dirección y entrada de la clínica',
    'Required check-in time': 'Hora de registro en la clínica', 'Return estimate and companion request': 'Hora estimada de regreso y solicitud de acompañante',
    'Will the driver wait during my appointment?': '¿El chofer me esperará durante la cita?',
    'Ask when requesting the trip. A scheduled return, a call-when-ready pickup and a driver waiting on site are different arrangements; waiting availability and charges require team confirmation.': 'Pregúntelo al pedir el viaje. Un regreso programado, una recogida cuando usted llame y un chofer que espera en el lugar son servicios distintos; el equipo debe confirmar si es posible esperar y su costo.',
    'Can I use this after sedation?': '¿Puedo usar este servicio después de una sedación?',
    'Ask the clinic what escort and discharge arrangements it requires. Transportation alone may not meet its responsible-adult policy; the clinic and transportation team must confirm the plan.': 'Pregunte a la clínica qué acompañante y qué condiciones de salida exige. Es posible que el transporte por sí solo no cumpla su política de adulto responsable; la clínica y el equipo de transporte deben confirmar el plan.',
    'Appointment location and required arrival': 'Lugar de la cita y hora de llegada', 'Walking or wheelchair assistance': 'Ayuda para caminar o silla de ruedas',
    'Return ride and companion arrangements': 'Regreso y acompañante',
    'Choose doctor appointments and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija citas médicas y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # facility transportation
    'Assisted living and nursing facility transportation': 'Transporte para residencias y asilos',
    'Coordinated transportation for assisted living and nursing facility residents.': 'Transporte coordinado para residentes de residencias de vida asistida y asilos.',
    'Facility staff or families can share resident transportation needs, pickup access, appointment details and the receiving contact. Confirm handoff responsibilities and return arrangements with the team.': 'El personal del centro o la familia pueden compartir las necesidades de transporte del residente, el acceso para la recogida, los datos de la cita y el contacto que lo recibirá. Confirme con el equipo quién entrega y recibe al residente y cómo será el regreso.',
    'Can a facility coordinate transportation for a resident?': '¿Un centro puede coordinar el transporte de un residente?',
    'Yes. A facility coordinator can provide trip details and assistance needs for the transportation team to review.': 'Sí. Un coordinador del centro puede dar los datos del viaje y la ayuda necesaria para que el equipo de transporte los revise.',
    'For assisted living and nursing facility residents whose family or care team is coordinating a non-emergency trip.': 'Para residentes de residencias de vida asistida y asilos cuya familia o equipo de cuidado coordina un viaje no urgente.',
    'Facility transportation connects the resident, the sending facility and the receiving destination. Planning should identify who will have the resident ready, where the driver should meet them, and who will receive them after the trip. Confirm mobility needs, access arrangements and the return contact before transportation is accepted.': 'El transporte de centros conecta al residente, al centro que lo envía y al destino que lo recibe. Hay que definir quién tendrá listo al residente, dónde lo recogerá el chofer y quién lo recibirá al llegar. Confirme la movilidad, el acceso y el contacto para el regreso antes de que se acepte el transporte.',
    'Coordination with a family or facility contact': 'Coordinación con un familiar o un contacto del centro', 'Resident mobility and pickup-access review': 'Revisión de la movilidad del residente y del acceso para la recogida',
    'Sending and receiving handoff details': 'Datos de entrega y recepción', 'Facility name, entrance and coordinating contact': 'Nombre del centro, entrada y contacto que coordina',
    'Resident’s current mobility and assistance needs': 'Movilidad actual del residente y ayuda que necesita', 'Receiving contact and return arrangements': 'Contacto que recibe y plan de regreso',
    'Can facility staff request the ride?': '¿El personal del centro puede pedir el viaje?',
    'Yes. A coordinator or family member can provide trip details. The team then reviews availability, assistance and handoff arrangements before confirming transportation.': 'Sí. Un coordinador o un familiar puede dar los datos del viaje. Después, el equipo revisa la disponibilidad, la ayuda y la entrega antes de confirmar el transporte.',
    'Can a family member or caregiver come along?': '¿Puede acompañarle un familiar o cuidador?',
    'Request companion space before booking. Seating, assistance responsibilities and any additional charges must be confirmed by the team.': 'Pida lugar para un acompañante antes de reservar. El equipo debe confirmar el asiento, quién ayudará al pasajero y cualquier costo adicional.',
    'Resident mobility and boarding needs': 'Movilidad del residente y necesidades para subir', 'Facility and receiving contact': 'Centro y contacto que recibe',
    'Pickup access, handoff and return arrangements': 'Acceso para la recogida, entrega y regreso',
    'Choose assisted living and nursing facility transportation and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija transporte para residencias y asilos y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # hospital discharges
    'Hospital discharges': 'Altas hospitalarias',
    'Transportation from the hospital to home or an agreed care destination.': 'Transporte del hospital a casa o a otro lugar de cuidado acordado.',
    'Coordinate your request with the discharge team. Share the expected ready time, destination, mobility needs and contact person; discharge readiness and ride availability must be confirmed.': 'Coordine su solicitud con el equipo de alta del hospital. Comparta la hora en que el paciente estará listo, el destino, las necesidades de movilidad y la persona de contacto; hay que confirmar que el alta esté lista y que haya un viaje disponible.',
    'Can a family member arrange a discharge ride?': '¿Un familiar puede organizar el viaje de alta?',
    'A family member or facility coordinator can request transportation and provide the pickup, destination and assistance details for review.': 'Un familiar o un coordinador del centro puede pedir el transporte y dar los datos de recogida, destino y ayuda para que el equipo los revise.',
    'For a patient being released from a hospital to home or another agreed destination, with the transport type reviewed by the care team.': 'Para un paciente que sale del hospital hacia su casa u otro destino acordado, con el tipo de transporte revisado por el equipo médico.',
    'Discharge transport depends on when the patient is actually ready to leave. Coordinate the pickup entrance, ready time, mobility needs and receiving contact with the discharge planner or nurse. If travel needs change, tell both teams before the ride; transportation does not replace discharge instructions or clinical care.': 'El transporte de alta depende de cuándo el paciente esté realmente listo para salir. Coordine con el planificador de alta o la enfermera la entrada de recogida, la hora, la movilidad y quién recibirá al paciente. Si cambian las necesidades del viaje, avise a ambos equipos antes de salir; el transporte no sustituye las instrucciones de alta ni la atención médica.',
    'Coordination with the discharge contact': 'Coordinación con el contacto de alta', 'Confirmed pickup and receiving destination': 'Recogida y destino confirmados',
    'Mobility and handoff planning': 'Planificación de la movilidad y la entrega', 'Hospital entrance and discharge-team contact': 'Entrada del hospital y contacto del equipo de alta',
    'Expected ready time, confirmed when released': 'Hora estimada, confirmada al darse el alta', 'Receiving person or facility and access details': 'Persona o centro que recibe y datos de acceso',
    'Can you pick up before the discharge is complete?': '¿Pueden recoger al paciente antes de que termine el alta?',
    'The hospital must confirm the patient is ready for the agreed transport. Share the estimated time early, then update the transportation team when discharge timing is confirmed.': 'El hospital debe confirmar que el paciente está listo para el transporte acordado. Comparta pronto la hora estimada y avise al equipo de transporte cuando se confirme la hora del alta.',
    'What if the patient cannot sit upright?': '¿Y si el paciente no puede ir sentado?',
    'Ask the discharge team which transport type is appropriate. Stretcher transport and clinical monitoring are not among Compassion Care’s confirmed services; do not assume a standard ride will meet those needs.': 'Pregunte al equipo de alta qué tipo de transporte es adecuado. El transporte en camilla y el monitoreo médico no están entre los servicios confirmados de Compassion Care; no suponga que un viaje normal cubrirá esas necesidades.',
    'Discharge ready time and coordinating contact': 'Hora del alta y contacto que coordina', 'Home or receiving facility destination': 'Destino: casa o centro que recibe',
    'Mobility needs and handoff arrangements': 'Necesidades de movilidad y entrega',
    'Choose hospital discharges and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija altas hospitalarias y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # rehabilitation
    'Rehabilitation appointments': 'Citas de rehabilitación',
    'Rides to physical therapy, rehabilitation and other scheduled recovery appointments.': 'Viajes a terapia física, rehabilitación y otras citas de recuperación programadas.',
    'Let the team know about walking aids, boarding needs and changes in mobility. Transportation supports getting to appointments; therapy and treatment remain with your healthcare professionals.': 'Avise al equipo si usa apoyos para caminar, si necesita ayuda para subir o si ha cambiado su movilidad. El transporte le ayuda a llegar a sus citas; la terapia y el tratamiento siguen a cargo de sus profesionales de salud.',
    'Can transportation be arranged for repeated therapy visits?': '¿Se puede organizar transporte para varias sesiones de terapia?',
    'Provide the dates, required arrival times and mobility needs so the team can review your schedule and suitable transportation.': 'Indique las fechas, las horas de llegada y sus necesidades de movilidad para que el equipo revise su horario y el transporte adecuado.',
    'For travel to physical therapy, rehabilitation and other scheduled recovery appointments.': 'Para viajes a terapia física, rehabilitación y otras citas de recuperación programadas.',
    'Recovery needs can change between appointments. Tell the team what walking aids or wheelchair arrangements are needed now, rather than relying on a previous trip’s details. Include the therapy location, arrival time and return estimate. Transportation helps you reach treatment; exercise instructions and clinical decisions remain with the treating professionals.': 'Las necesidades de recuperación pueden cambiar de una cita a otra. Dígale al equipo qué apoyos para caminar o qué silla de ruedas necesita ahora, en lugar de basarse en un viaje anterior. Incluya el lugar de la terapia, la hora de llegada y la hora estimada de regreso. El transporte le ayuda a llegar al tratamiento; los ejercicios y las decisiones médicas siguen a cargo de sus profesionales de salud.',
    'Planning around therapy appointments': 'Planificación según sus citas de terapia', 'Review of current mobility and access needs': 'Revisión de su movilidad y acceso actuales',
    'Requests for repeated visits and returns': 'Solicitudes de visitas recurrentes y regresos', 'Therapy dates, location and arrival times': 'Fechas, lugar y horas de llegada de la terapia',
    'Current walking aid or wheelchair needs': 'Apoyo para caminar o silla de ruedas que usa ahora', 'Changes in boarding ability or assistance': 'Cambios en su capacidad para subir o en la ayuda que necesita',
    'Can I request transport for a course of therapy?': '¿Puedo pedir transporte para todo un tratamiento de terapia?',
    'Yes. Provide the dates and expected appointment times so the team can review the full transportation request.': 'Sí. Indique las fechas y las horas de las citas para que el equipo revise la solicitud completa.',
    'Does the driver provide rehabilitation treatment?': '¿El chofer da tratamiento de rehabilitación?',
    'This is a transportation service. Therapy, transfers requiring clinical support and treatment instructions must be handled by the appropriate healthcare professionals.': 'Este es un servicio de transporte. La terapia, los traslados que requieren apoyo médico y las instrucciones de tratamiento deben estar a cargo de los profesionales de salud adecuados.',
    'Therapy dates and required arrival times': 'Fechas de terapia y horas de llegada', 'Walking aids or wheelchair requirements': 'Apoyos para caminar o silla de ruedas',
    'Return arrangements and access needs': 'Plan de regreso y necesidades de acceso',
    'Choose rehabilitation appointments and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija citas de rehabilitación y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # wheelchair
    'Wheelchair transportation': 'Transporte en silla de ruedas',
    'Accessible transportation arranged around your wheelchair and assistance needs.': 'Transporte accesible planeado según su silla de ruedas y la ayuda que necesita.',
    'Include your wheelchair type, pickup access and any assistance requirements. The team must confirm vehicle compatibility and pickup arrangements before accepting the ride.': 'Indique el tipo de silla de ruedas, el acceso para la recogida y la ayuda que necesita. El equipo debe confirmar que el vehículo es compatible y cómo será la recogida antes de aceptar el viaje.',
    'What details are needed for wheelchair transportation?': '¿Qué datos se necesitan para el transporte en silla de ruedas?',
    'Share your wheelchair type, pickup and destination addresses, appointment time and access conditions so the team can check suitability.': 'Comparta el tipo de silla, las direcciones de recogida y destino, la hora de la cita y las condiciones de acceso para que el equipo verifique que el viaje es adecuado.',
    'For passengers whose trip requires wheelchair access and a vehicle compatible with their chair and assistance needs.': 'Para pasajeros que necesitan acceso para silla de ruedas y un vehículo compatible con su silla y la ayuda que requieren.',
    'Wheelchair transportation planning covers more than vehicle space. The team needs to review the chair, boarding access and how the wheelchair and passenger will be secured. A power chair, scooter, wider chair or difficult entrance needs advance discussion; suitability is confirmed for the individual trip.': 'Planear un viaje en silla de ruedas es más que tener espacio en el vehículo. El equipo necesita revisar la silla, el acceso para subir y cómo se asegurarán la silla y el pasajero. Una silla eléctrica, un scooter, una silla más ancha o una entrada difícil se deben hablar con anticipación; se confirma si es adecuado para cada viaje.',
    'Review of chair and vehicle compatibility': 'Revisión de la compatibilidad entre la silla y el vehículo', 'Access planning at pickup and destination': 'Planificación del acceso en la recogida y el destino',
    'Boarding and securement arrangements': 'Cómo subir y asegurar la silla', 'Manual chair, power chair or scooter type': 'Silla manual, silla eléctrica o scooter',
    'Chair dimensions and combined weight if requested': 'Medidas de la silla y peso combinado, si se piden', 'Ramps, elevators, stairs and doorway access': 'Rampas, elevadores, escaleras y acceso por la puerta',
    'Can I stay in my wheelchair during the ride?': '¿Puedo quedarme en mi silla de ruedas durante el viaje?',
    'Tell the team that you need to remain seated in your chair. They must confirm the vehicle, chair compatibility and appropriate securement before accepting the trip.': 'Dígale al equipo que necesita permanecer sentado en su silla. Deben confirmar el vehículo, la compatibilidad de la silla y la forma adecuada de asegurarla antes de aceptar el viaje.',
    'Can the driver carry a wheelchair up stairs?': '¿El chofer puede subir una silla de ruedas por escaleras?',
    'Do not assume stair carrying or lifting is included. Describe every step and access barrier in advance so the team can review an appropriate arrangement.': 'No suponga que se incluye cargar la silla por escaleras o levantar al pasajero. Describa con anticipación cada escalón y obstáculo de acceso para que el equipo revise la mejor opción.',
    'Wheelchair type and access requirements': 'Tipo de silla y necesidades de acceso', 'Pickup and destination entrance details': 'Datos de la entrada en la recogida y el destino',
    'Assistance needs and required arrival': 'Ayuda que necesita y hora de llegada',
    'Choose wheelchair transportation and prepare the trip details. The transportation team must review your request, vehicle suitability and availability before confirming pickup. A calendar appointment or prepared request alone does not confirm transportation.': 'Elija transporte en silla de ruedas y prepare los datos del viaje. El equipo debe revisar su solicitud, el vehículo adecuado y la disponibilidad antes de confirmar la recogida. Una cita en el calendario o una solicitud preparada no confirman el viaje por sí solas.',
    # facilities page
    'A transportation partner for your patients and residents': 'Un aliado de transporte para sus pacientes y residentes',
    'Discharge planners, case managers, social workers and facility coordinators can refer non-emergency rides in one step.': 'Planificadores de alta, administradores de casos, trabajadores sociales y coordinadores de centros pueden solicitar viajes no urgentes en un solo paso.',
    'What we handle': 'Lo que atendemos', 'Hospital discharges home or to a care facility': 'Altas hospitalarias a casa o a un centro de cuidado',
    'Recurring dialysis and therapy schedules': 'Horarios recurrentes de diálisis y terapia', 'Doctor and specialist appointments for residents': 'Citas médicas y con especialistas para residentes',
    'Wheelchair and ambulatory passengers': 'Pasajeros en silla de ruedas y ambulatorios', 'How referrals work': 'Cómo funcionan las solicitudes',
    'Send the passenger’s trip details below or call 214-566-3869. The team reviews mobility needs, vehicle suitability and timing, then confirms directly with you. Please leave out diagnoses, medical records and insurance numbers.': 'Envíe abajo los datos del viaje del pasajero o llame al 214-566-3869. El equipo revisa la movilidad, el vehículo adecuado y el horario, y luego le confirma directamente. Por favor no incluya diagnósticos, expedientes médicos ni números de seguro.',
    'Standing schedules': 'Horarios fijos',
    'For residents with weekly dialysis or therapy, ask about a recurring schedule so each trip doesn’t need a new request.': 'Para residentes con diálisis o terapia cada semana, pregunte por un horario recurrente para no tener que pedir cada viaje por separado.',
    # privacy
    'Privacy notice': 'Aviso de privacidad',
    'Last updated November 30, 2026. This notice explains what Compassion Care Transport collects on this website and how it is used.': 'Última actualización: 30 de noviembre de 2026. Este aviso explica qué información recopila Compassion Care Transport en este sitio web y cómo la usa.',
    'What we collect': 'Qué recopilamos', 'Ride requests:': 'Solicitudes de viaje:',
    'passenger or contact name, callback phone, pickup and destination addresses, the time you need to arrive, return or recurring trip details, and any mobility or access needs you choose to share.': 'nombre del pasajero o del contacto, teléfono para devolver la llamada, direcciones de recogida y destino, la hora a la que necesita llegar, datos del regreso o de viajes recurrentes, y cualquier necesidad de movilidad o acceso que decida compartir.',
    'Facility referrals:': 'Solicitudes de centros:', 'the facility name and your role, plus the same trip details.': 'el nombre del centro y su cargo, además de los mismos datos del viaje.',
    'Conversations with Pamela:': 'Conversaciones con Pamela:',
    'what you say or type to our website assistant during a call, so she can answer and fill in your ride request.': 'lo que usted dice o escribe a nuestra asistente del sitio web durante una llamada, para que pueda responder y llenar su solicitud de viaje.',
    'We do not ask for diagnoses, medical records, Social Security numbers, insurance member IDs or payment card numbers on this website. Please don\'t share them here.': 'En este sitio web no pedimos diagnósticos, expedientes médicos, números de Seguro Social, números de afiliado del seguro ni números de tarjetas de pago. Por favor no los comparta aquí.',
    'How we use it': 'Cómo la usamos', 'To review your request, check availability and call you back to confirm a ride.': 'Para revisar su solicitud, verificar la disponibilidad y llamarle para confirmar el viaje.',
    'To send you messages about a ride you requested.': 'Para enviarle mensajes sobre un viaje que usted pidió.', 'To keep the website working and safe from abuse.': 'Para que el sitio web funcione bien y esté protegido contra abusos.',
    'We do not sell your information or use it for advertising.': 'No vendemos su información ni la usamos para publicidad.',
    'Services that help us': 'Servicios que nos ayudan', 'Pamela, our voice assistant,': 'Pamela, nuestra asistente de voz,',
    'runs on Google\'s Gemini service. Your voice and messages are sent to Google to produce her replies.': 'funciona con el servicio Gemini de Google. Su voz y sus mensajes se envían a Google para generar sus respuestas.',
    'Hosting and site analytics': 'El alojamiento y las estadísticas del sitio', 'are provided by Vercel. Analytics count visits and button taps without identifying you.': 'los proporciona Vercel. Las estadísticas cuentan visitas y toques de botones sin identificarle.',
    'Weather, sports and drive-time answers': 'Las respuestas sobre el clima, los deportes y el tiempo de manejo',
    'come from public services. Only the places or team you ask about are sent, not your name.': 'vienen de servicios públicos. Solo se envían los lugares o el equipo por los que pregunta, no su nombre.',
    'Your choices': 'Sus opciones', 'You can call us at': 'Puede llamarnos al',
    'instead of using the website or Pamela. To ask what we hold about you, or to have it corrected or deleted, call us or email': 'en lugar de usar el sitio web o a Pamela. Para saber qué información tenemos sobre usted, o para corregirla o borrarla, llámenos o escriba a',
    'This website is for non-emergency transportation. In an emergency, call 911.': 'Este sitio web es para transporte no urgente. En una emergencia, llame al 911.',
    # accessibility
    'Last updated November 30, 2026. Many of the people we drive use wheelchairs, walkers or hearing aids, and some read with screen readers. Our website should work for them too.': 'Última actualización: 30 de noviembre de 2026. Muchas de las personas que transportamos usan silla de ruedas, andadera o aparatos auditivos, y algunas leen con lectores de pantalla. Nuestro sitio web también debe funcionar para ellas.',
    'What we have done': 'Lo que hemos hecho', 'We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2, level AA.': 'Buscamos cumplir las Pautas de Accesibilidad para el Contenido Web (WCAG) 2.2, nivel AA.',
    'Pages work with a keyboard, include a skip link and use clear headings.': 'Las páginas funcionan con teclado, tienen un enlace para saltar al contenido y usan títulos claros.',
    'Text has strong color contrast, and buttons are large enough to tap.': 'El texto tiene buen contraste de color y los botones son lo bastante grandes para tocarlos.',
    'Background films can be paused, and they stop on their own if your device asks for reduced motion.': 'Los videos de fondo se pueden pausar y se detienen solos si su dispositivo pide reducir el movimiento.',
    'Pamela, our assistant, can be used by voice or by typing, and her replies also appear as text.': 'Puede hablar con Pamela, nuestra asistente, por voz o por escrito, y sus respuestas también aparecen como texto.',
    'The whole site is also available in': 'Todo el sitio también está disponible en', 'Something hard to use?': '¿Algo es difícil de usar?',
    'Tell us and we\'ll fix it, and we\'ll help you arrange your ride another way in the meantime. Call': 'Díganos y lo arreglaremos; mientras tanto, le ayudaremos a pedir su viaje de otra forma. Llame al',
    'or email': 'o escriba a',
}
ATTRS = {'Breadcrumb': 'Ruta de navegación'}


def counties_es(c):
    names = c.replace(' counties', '').replace(' County', '').replace(',', '').split()
    names = [n for n in names if n != 'and']
    return f'el condado de {names[0]}' if len(names) == 1 else 'los condados de ' + ', '.join(names[:-1]) + ' y ' + names[-1]


AREA_WORDS = [('the Southwestern Medical District', 'el Southwestern Medical District'), ('the Fort Worth Medical District near downtown', 'el Fort Worth Medical District cerca del centro'),
              ('the Near Southside', 'el Near Southside'), ('the entertainment district', 'la zona de entretenimiento'), ('the I-20 corridor', 'el corredor de la I-20'),
              ('historic downtown McKinney', 'el centro histórico de McKinney'), ('the US-75 and SH-121 corridors', 'los corredores de la US-75 y la SH-121'),
              ('east, west and Legacy-area Plano', 'el este, el oeste y la zona Legacy de Plano'), ('central and south Arlington', 'el centro y el sur de Arlington'),
              ('west Fort Worth', 'el oeste de Fort Worth'), ('south Irving', 'el sur de Irving'), ('North Dallas', 'el norte de Dallas'),
              ('the President George Bush Turnpike', 'la President George Bush Turnpike'), ('the Dallas North Tollway', 'la Dallas North Tollway'),
              (' between Dallas and Arlington ', ' entre Dallas y Arlington '), (' along ', ' a lo largo de '), (' near ', ' cerca de '), (' and ', ' y '), (', y ', ' y ')]


def area_es(a):
    for en, es in AREA_WORDS:
        a = a.replace(en, es)
    return a


def city_main(key, name, county, areas, near, slug, form):
    links = ''.join(f'<li><a href="/es/services/{s}/">{t} en {name}</a></li>' for s, t in
                    [(s, TEXT[n]) for s, n in zip(SERVICES, ['Wheelchair transportation', 'Ambulatory transportation', 'Hospital discharges', 'Doctor appointments',
                                                             'Dialysis transportation', 'Rehabilitation appointments', 'Assisted living and nursing facility transportation'])])
    nearby = ', '.join(f'<a href="/es/dallas-fort-worth/{slug(n)}/">{n}</a>' for n in near)
    return (f'<main id="main" class="container service-page"><nav aria-label="Ruta de navegación"><a href="/es/">Inicio</a> / <a href="/es/dallas-fort-worth/">Área de servicio</a></nav>'
            f'<h1>Transporte médico no urgente en {name}</h1>'
            f'<p class="lead">Viajes en silla de ruedas y ambulatorios desde hogares de {name} a hospitales, clínicas, centros de diálisis y centros de cuidado. Atendemos {name}, en {counties_es(county)}. Llame al <a href="tel:+12145663869">214-566-3869</a>.</p>'
            f'<section><h2>Viajes en todo {name}</h2><p>Compassion Care Transport planea viajes no urgentes para pasajeros en {area_es(areas)}. La recogida y el destino pueden ser una casa, un hospital, una clínica, un consultorio médico, un asilo o una residencia de vida asistida. Comparta las dos direcciones y el equipo confirmará la disponibilidad, el vehículo adecuado y la ayuda para su viaje.</p></section>'
            f'<section class="trip-checklist"><h2>Transporte para pasajeros de {name}</h2><ul>{links}</ul></section>'
            f'<section><h2>Viajes recurrentes y de regreso</h2><p>Las citas de diálisis, terapia y seguimiento suelen repetirse cada semana. Pregunte por un horario recurrente y por el regreso cuando pida su primer viaje, para que el equipo pueda planear todo el trayecto.</p></section>'
            f'<section><h2>No es un servicio de emergencia</h2><p>Para dolor de pecho, dificultad para respirar, una caída con lesiones o cualquier emergencia, llame al 911. Compassion Care ofrece solo transporte programado y no urgente.</p></section>'
            f'<p>También atendemos las ciudades cercanas de {nearby}.</p>{form}')


def replace_text(t):
    for en in sorted(TEXT, key=len, reverse=True):
        t = re.sub(r'(>\s*)' + re.escape(en) + r'(\s*<)', lambda m, es=TEXT[en]: m.group(1) + es + m.group(2), t)
        t = re.sub(r'((?:alt|aria-label|placeholder|title)=")' + re.escape(en) + '"', lambda m, es=TEXT[en]: m.group(1) + esc(es) + '"', t)
    for en, es in ATTRS.items():
        t = t.replace(f'aria-label="{en}"', f'aria-label="{es}"')
    return t


def es_links(t, has_form):
    def fix(m):
        p = m.group(1)
        if p in ('/#services', '/#mission', '/#questions'):
            p = '/es/#servicios'
        elif p == '/#request':
            p = '#request' if has_form else '/es/#request'
        elif p == '/#service-area':
            p = '/es/dallas-fort-worth/'
        elif p == '/':
            p = '/es/'
        elif re.match(r'/(services|dallas-fort-worth|for-facilities|privacy|accessibility)/', p):
            p = '/es' + p
        return f'href="{p}"'
    return re.sub(r'href="(/[^"]*)"', fix, t)


def alternates(t, en_path):
    t = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', t)
    alt = (f'<link rel="alternate" hreflang="en" href="{ORIGIN}{en_path}"><link rel="alternate" hreflang="es" href="{ORIGIN}/es{en_path}">'
           f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{en_path}">')
    return t.replace('<link rel="canonical"', alt + '<link rel="canonical"', 1)


def switch(t, href, label, lang):
    """Visible language switch in the header (before the request button) and the footer."""
    t = re.sub(r'<a class="lang-switch"[^>]*>[^<]*</a>', '', t)
    link = f'<a class="lang-switch" href="{href}" hreflang="{lang}" lang="{lang}">{label}</a>'
    t = re.sub(r'(<div class="container nav">.*?</nav>)', lambda m: m.group(1) + link, t, count=1, flags=re.S)
    return re.sub(r'<a href="[^"]*" hreflang="(?:es|en)">(?:Español|English)</a>', f'<a href="{href}" hreflang="{lang}">{label}</a>', t)


def to_spanish(t, en_path, main=None, title=None, desc=None):
    if main is not None:
        t = t[:t.index('<main')] + main + t[t.index('</main>'):]
    has_form = 'id="ride-form"' in t
    for en, es in CHROME:
        t = t.replace(en, es)
    for en, es in OPTIONS:
        t = t.replace(f'<option>{en}</option>', f'<option value="{en}">{es}</option>').replace(f'<option selected>{en}</option>', f'<option value="{en}" selected>{es}</option>')
    t = t.replace('<a href="/es/accessibility/" hreflang="es">Spanish</a>', '<a href="/accessibility/" hreflang="en">inglés</a>')
    t = replace_text(t)
    t = re.sub(r'<nav id="main-navigation".*?</nav>', NAV_ES, t, count=1, flags=re.S)
    t = es_links(t, has_form).replace('<a href="/es/">English</a>', '<a href="/" hreflang="en">English</a>')
    t = t.replace('<html lang="en">', '<html lang="es">').replace('content="en_US"', 'content="es_US"')
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + ORIGIN + '/es' + en_path, t, count=1)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + ORIGIN + '/es' + en_path, t, count=1)
    if title:
        t = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', t, count=1)
        t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), t, count=1)
    if desc:
        t = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + esc(desc), t)
    t = alternates(t, en_path)
    return switch(t, en_path, 'English', 'en')


def write(path, text):
    f = D / path.strip('/') / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


src = (ROOT / 'scripts/pages.py').read_text()
CITIES = ast.literal_eval(re.search(r'^CITIES = (\[.*?^\])', src, re.S | re.M).group(1))
slug = lambda name: next(c[0] for c in CITIES if c[1] == name)
read = lambda p: (D / p.strip('/') / 'index.html').read_text()
ES_FORM_PAGE = read('/es/')
ES_FORM = ES_FORM_PAGE[ES_FORM_PAGE.index('<section id="request"'):ES_FORM_PAGE.index('</section>', ES_FORM_PAGE.index('<section id="request"')) + 10]
made = []

for p in PAGES:
    write('/es' + p, to_spanish(read(p), p, title=META[p][0], desc=META[p][1])); made.append('/es' + p)

for key, name, county, areas, near in CITIES:
    p = f'/dallas-fort-worth/{key}/'
    write('/es' + p, to_spanish(read(p), p, main=city_main(key, name, county, areas, near, slug, ES_FORM),
                                title=f'Transporte Médico en {name}, TX | Compassion Care',
                                desc=f'Transporte no urgente en silla de ruedas y ambulatorio en {name}, TX para citas, diálisis y altas hospitalarias. Llame al 214-566-3869.'))
    made.append('/es' + p)

groups = {}
for c in CITIES:
    groups.setdefault('Condado de ' + c[2].split(' and ')[0].split(',')[0].replace(' counties', '').replace(' County', ''), []).append(c)
hub = ''.join(f'<section class="trip-checklist"><h2>{g}</h2><ul>' + ''.join(f'<li><a href="/es/dallas-fort-worth/{c[0]}/">{c[1]}</a></li>' for c in cs) + '</ul></section>' for g, cs in groups.items())
write('/es/dallas-fort-worth/', to_spanish(read('/dallas-fort-worth/'), '/dallas-fort-worth/',
      main='<main id="main" class="container service-page"><nav aria-label="Ruta de navegación"><a href="/es/">Inicio</a> / Área de servicio</nav>'
           '<h1>Transporte médico en todo Dallas–Fort Worth</h1><p class="lead">Viajes no urgentes en silla de ruedas y ambulatorios en estas comunidades y sus alrededores. ¿No ve su ciudad? Llame al 214-566-3869; el equipo revisa cada recogida.</p>'
           + hub + ES_FORM,
      title='Área de Servicio en Dallas–Fort Worth | Compassion Care Transport',
      desc='Ciudades donde Compassion Care ofrece transporte médico no urgente en Dallas–Fort Worth. Llame al 214-566-3869 para confirmar su recogida.'))
made.append('/es/dallas-fort-worth/')

# Spanish landing page: built by pages.py; give it the same chrome and twin links.
write('/es/', to_spanish(ES_FORM_PAGE, '/'))

# English pages: header switch, footer link and hreflang pointing at the Spanish twin.
for f in D.rglob('index.html'):
    rel = '/' if f.parent == D else '/' + str(f.parent.relative_to(D)) + '/'
    if rel.startswith('/es/'):
        continue
    if not (D / ('es' + rel).strip('/') / 'index.html').exists():
        continue
    t = alternates(f.read_text(), rel)
    f.write_text(switch(t, '/es' + rel, 'Español', 'es'))

sm = D / 'sitemap.xml'
locs = re.findall(r'<loc>(.*?)</loc>', sm.read_text())
locs += [ORIGIN + u for u in made if ORIGIN + u not in locs]
sm.write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{l}</loc></url>' for l in locs) + '</urlset>')
print(len(made), 'Spanish pages;', len(locs), 'sitemap urls')
