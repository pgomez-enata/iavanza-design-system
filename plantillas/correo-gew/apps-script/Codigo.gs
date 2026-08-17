/**
 * Envío automático del acuse de recibo (correo A) de la convocatoria GEW 2026 · RD.
 *
 * CÓMO SE INSTALA — ver COMO-ENVIAR.md, paso 3.
 *
 * ⚠️ Va la versión SIN IMÁGENES a propósito. La versión con imagen necesita que el PNG
 *    de la cabecera esté subido a https://www.enlata.do/assets/img/gew2026; mientras no lo esté, la imagen saldría
 *    rota. Cuando se suba, cambia HTML por el contenido de correo-A-acuse.html.
 *
 * ⚠️ Se envían LAS DOS partes: htmlBody y body. MailApp exige `body` y NO lo deduce del
 *    HTML; sin él, quien lea el correo en texto plano recibe un mensaje vacío.
 *
 * NO EDITES ESTE ARCHIVO A MANO: sale de correo.py, que a su vez lee 03_CORREOS.md.
 */

// Columna de la hoja de respuestas → marcador de la plantilla.
// Ajusta los nombres a los títulos EXACTOS de tus preguntas del formulario.
var COLUMNAS = {
  "Correo electrónico": "_EMAIL",
  "Nombre y apellido": "NOMBRE",
  "Nombre de la actividad": "NOMBRE_ACTIVIDAD"
};

// Lo que se usa cuando la columna viene vacía.
var POR_DEFECTO = {
  "FECHA_NOTIFICACION": "28 de agosto",
  "LINK_TDR": "https://www.enlata.do/gew",
  "LINK_CARPETA": "https://www.enlata.do/gew",
  "LINK_CIERRE": "https://www.enlata.do/gew"
};

var ASUNTO = "Recibimos tu actividad para GEW 2026 · {{NOMBRE_ACTIVIDAD}}";
var HTML = `<!DOCTYPE html>
<html lang="es-DO" dir="ltr" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<meta http-equiv="X-UA-Compatible" content="IE=edge" />
<meta name="color-scheme" content="light" />
<meta name="supported-color-schemes" content="light" />
<title>Recibimos tu actividad para GEW 2026 · {{NOMBRE_ACTIVIDAD}}</title>
<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch>
</o:OfficeDocumentSettings></xml>
<style>body,table,td,p,h1,h2,div,a,li{font-family:Arial,sans-serif !important}</style>
<![endif]-->
<style>
@media only screen and (max-width:620px){
  .pad{padding-left:16px !important;padding-right:16px !important}
  .h1{font-size:22px !important;line-height:28px !important}
}
</style>
</head>
<body lang="es-DO" dir="ltr" style="margin:0;padding:0;background-color:#F3F4F4;">
<div style="display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;mso-hide:all">Lo revisamos y te respondemos con fecha. Esto es lo que sigue.</div><div style="display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;mso-hide:all">&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#F3F4F4" style="background-color:#F3F4F4">
<tr><td align="center" style="padding:24px 8px">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<div style="max-width:600px;margin:0 auto">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#FFFFFF" style="max-width:600px;background-color:#FFFFFF;border:1px solid #E8EFEF">
<tr><td height="6" bgcolor="#0262E5" style="height:6px;font-size:1px;line-height:1px;background-color:#0262E5">&nbsp;</td></tr>
<tr><td class="pad" bgcolor="#0262E5" style="background-color:#0262E5;padding:24px"><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:18px;line-height:24px;font-weight:700;color:#FFFFFF;letter-spacing:.02em">GEW 2026 · RD<br /><span style="font-size:13px;line-height:18px;font-weight:400;color:#FFFFFF">Mesa de Articulación · Fundación Enlata × IAvanza Media</span></div></td></tr><tr><td class="pad" style="padding:32px 24px 0"><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:13px;line-height:18px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#0262E5">Acuse de recibo</div><h1 class="h1" style="margin:8px 0 0;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:25px;line-height:32px;font-weight:700;color:#353535">Recibimos tu actividad</h1><table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:16px"><tr><td width="56" height="3" bgcolor="#0262E5" style="width:56px;height:3px;font-size:1px;line-height:1px">&nbsp;</td></tr></table></td></tr>
<tr><td class="pad" style="padding:24px 24px 0"><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left">Hola {{NOMBRE}},</p><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left">Recibimos <strong style="font-weight:700;color:#353535">{{NOMBRE_ACTIVIDAD}}</strong> para la Semana Global de Emprendimiento 2026. Gracias por meter mano.</p><h2 style="margin:24px 0 8px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:20px;line-height:26px;font-weight:700;color:#353535">Qué pasa ahora</h2><ol style="margin:0 0 16px;padding:0 0 0 22px"><li style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;padding-bottom:8px;mso-margin-bottom-alt:8px;mso-line-height-rule:exactly">Revisamos y, si hace falta aclarar algo, te escribimos o te llamamos.</li><li style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;padding-bottom:8px;mso-margin-bottom-alt:8px;mso-line-height-rule:exactly">Evaluamos tu actividad junto con las demás y armamos el calendario del mes.</li><li style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;padding-bottom:8px;mso-margin-bottom-alt:8px;mso-line-height-rule:exactly"><strong style="font-weight:700;color:#353535">Te notificamos por correo antes del {{FECHA_NOTIFICACION}}</strong>, con el resultado y el nivel de acompañamiento.</li></ol><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 16px"><tr><td width="4" bgcolor="#0262E5" style="width:4px;font-size:1px;line-height:1px">&nbsp;</td><td bgcolor="#F3F4F4" style="padding:16px 20px;border:1px solid #E8EFEF;border-left:0"><p style="margin:0;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left"><strong style="font-weight:700;color:#353535">Estar inscrito todavía no es estar dentro.</strong> Nuestra capacidad de cobertura es limitada: hay un tope de actividades que podemos acompañar por día. Preferimos decirte que no a tiempo antes que fallarte en noviembre. Si no entras en el nivel que pediste, te decimos exactamente por qué.</p></td></tr></table><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left"><strong style="font-weight:700;color:#353535">Tu evento sigue siendo tuyo.</strong> Contenido, ponentes, lugar, permisos y ejecución los decides tú. Nosotros ponemos el registro, la cobertura, la difusión, el diseño, la posible transmisión, la reportería y tu ficha en el <strong style="font-weight:700;color:#353535">Libro de Impacto GEW 2026</strong>.</p><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left"><strong style="font-weight:700;color:#353535">Si te falta algo</strong>, escríbenos por WhatsApp al 809-000-0000: puede que alguien en la mesa ya lo tenga resuelto —un salón, un ponente, una plataforma—. Y <strong style="font-weight:700;color:#353535">si cambia tu fecha, avísanos el mismo día</strong>: un choque detectado en agosto se arregla; en noviembre, no.</p><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left">Una aclaración desde ahora: los patrocinadores del movimiento aparecerán en <strong style="font-weight:700;color:#353535">al menos un tipo de las piezas que nosotros produzcamos</strong> para tu actividad y en las piezas del movimiento. En las piezas que haces tú no se meten. Si eso choca con alguna exclusividad que ya comprometiste, dilo y lo conversamos.</p><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left">Y lo que esperamos de ti: que cuando hables de esto, no hables solo de tu evento. Habla del movimiento y de quiénes lo están apoyando. Si cada quien habla solo de lo suyo, esto es un calendario. Si hablamos todos de todos, es un movimiento.</p><p style="margin:0 0 16px;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:26px;color:#353535;text-align:left">Nos vemos en noviembre.</p><table role="presentation" cellpadding="0" cellspacing="0" border="0" align="left" style="margin:8px 0 24px"><tr><td bgcolor="#0262E5" style="background-color:#0262E5;border-radius:8px;padding:14px 28px"><a href="{{LINK_TDR}}" style="display:inline-block;font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:20px;font-weight:700;color:#FFFFFF;text-decoration:none">Cómo funciona todo</a></td></tr></table><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td height="8" style="font-size:1px;line-height:1px">&nbsp;</td></tr></table></td></tr>
<tr><td class="pad" style="padding:32px 24px 24px;border-top:1px solid #E8EFEF"><table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-bottom:16px"><tr><td width="96" height="4" bgcolor="#0262E5" style="width:96px;height:4px;font-size:1px;line-height:1px">&nbsp;</td><td width="32" height="4" bgcolor="#71DFE2" style="width:32px;height:4px;font-size:1px;line-height:1px">&nbsp;</td></tr></table><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;line-height:22px;font-weight:700;color:#353535">Mesa de Articulación GEW 2026 · RD</div><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:14px;line-height:20px;font-weight:400;color:#3F566D">Fundación Enlata × IAvanza Media</div><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:14px;line-height:20px;font-weight:400;color:#3F566D">Piero Gómez · <a href="mailto:nombre@ejemplo.org" style="color:#0262E5;text-decoration:underline">nombre@ejemplo.org</a> · WhatsApp <a href="https://wa.me/18090000000" style="color:#0262E5;text-decoration:underline">809-000-0000</a></div><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:14px;line-height:20px;font-weight:400;color:#3F566D"><a href="mailto:hola@ejemplo.org" style="color:#0262E5;text-decoration:underline">hola@ejemplo.org</a> · <a href="https://www.enlata.do" style="color:#0262E5;text-decoration:underline">enlata.do</a></div><div style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:13px;line-height:20px;font-weight:400;color:#3F566D">Semana Global de Emprendimiento 2026 · del 31 de octubre al 30 de noviembre, semana núcleo del 16 al 20</div></td></tr>
</table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px">
<tr><td class="pad" style="padding:24px"><p style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:13px;line-height:20px;color:#3F566D;margin:0 0 6px">Recibes este correo porque inscribiste una actividad en la convocatoria GEW 2026 · República Dominicana.</p><p style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:13px;line-height:20px;color:#3F566D;margin:0 0 6px">Responsable del tratamiento: Fundación Enlata, RNC 000000000, Santo Domingo, República Dominicana.</p><p style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:13px;line-height:20px;color:#3F566D;margin:0 0 6px">Para acceder, rectificar o suprimir tus datos, escribe a <a href="mailto:hola@ejemplo.org" style="color:#3F566D;text-decoration:underline">hola@ejemplo.org</a>.</p><p style="font-family:Archivo,Poppins,'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:13px;line-height:20px;color:#3F566D;margin:0 0 6px"><a href="https://www.enlata.do/privacidad" style="color:#3F566D;text-decoration:underline">Política de privacidad</a> · Datos tratados conforme a la Ley 172-13.</p></td></tr>
</table>
</div>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>
`;
var TEXTO = `Recibimos tu actividad para GEW 2026 · {{NOMBRE_ACTIVIDAD}}
===========================================================

Hola {{NOMBRE}},

Recibimos {{NOMBRE_ACTIVIDAD}} para la Semana Global de Emprendimiento 2026. Gracias por meter mano.

Qué pasa ahora

1. Revisamos y, si hace falta aclarar algo, te escribimos o te llamamos.
2. Evaluamos tu actividad junto con las demás y armamos el calendario del mes.
3. Te notificamos por correo antes del {{FECHA_NOTIFICACION}}, con el resultado y el nivel de acompañamiento.

Estar inscrito todavía no es estar dentro. Nuestra capacidad de cobertura es limitada: hay un tope de actividades que podemos acompañar por día. Preferimos decirte que no a tiempo antes que fallarte en noviembre. Si no entras en el nivel que pediste, te decimos exactamente por qué.

Tu evento sigue siendo tuyo. Contenido, ponentes, lugar, permisos y ejecución los decides tú. Nosotros ponemos el registro, la cobertura, la difusión, el diseño, la posible transmisión, la reportería y tu ficha en el Libro de Impacto GEW 2026.

Si te falta algo, escríbenos por WhatsApp al 809-000-0000: puede que alguien en la mesa ya lo tenga resuelto —un salón, un ponente, una plataforma—. Y si cambia tu fecha, avísanos el mismo día: un choque detectado en agosto se arregla; en noviembre, no.

Una aclaración desde ahora: los patrocinadores del movimiento aparecerán en al menos un tipo de las piezas que nosotros produzcamos para tu actividad y en las piezas del movimiento. En las piezas que haces tú no se meten. Si eso choca con alguna exclusividad que ya comprometiste, dilo y lo conversamos.

Y lo que esperamos de ti: que cuando hables de esto, no hables solo de tu evento. Habla del movimiento y de quiénes lo están apoyando. Si cada quien habla solo de lo suyo, esto es un calendario. Si hablamos todos de todos, es un movimiento.

Nos vemos en noviembre.

Cómo funciona todo: {{LINK_TDR}}

-- 
Mesa de Articulación GEW 2026 · RD
Fundación Enlata × IAvanza Media
Piero Gómez · nombre@ejemplo.org · WhatsApp 809-000-0000
hola@ejemplo.org · enlata.do
Semana Global de Emprendimiento 2026 · del 31 de octubre al 30 de noviembre, semana núcleo del 16 al 20

---
Recibes este correo porque inscribiste una actividad en la convocatoria GEW 2026 · República Dominicana.
Responsable: Fundación Enlata, RNC 000000000. Bajas y rectificaciones: hola@ejemplo.org
Política de privacidad: https://www.enlata.do/privacidad
Datos tratados conforme a la Ley 172-13.
`;

function onFormSubmit(e) {
  var v = {};
  for (var k in POR_DEFECTO) v[k] = POR_DEFECTO[k];

  var cabeceras = e.range.getSheet().getRange(1, 1, 1, e.range.getSheet().getLastColumn())
                   .getValues()[0];
  var fila = e.range.getValues()[0];
  var para = null;
  for (var i = 0; i < cabeceras.length; i++) {
    var destino = COLUMNAS[String(cabeceras[i]).trim()];
    if (!destino) continue;
    var valor = String(fila[i] || "").trim();
    if (destino === "_EMAIL") { para = valor; }
    else if (valor) { v[destino] = valor; }
  }
  if (!para) { Logger.log("Sin correo de destino en la fila; no se envía."); return; }

  MailApp.sendEmail({
    to: para,
    replyTo: "nombre@ejemplo.org",          // B pide responder a este correo
    name: "Mesa de Articulación GEW 2026 · RD",
    subject: rellenar(ASUNTO, v),
    htmlBody: rellenar(HTML, v),
    body: rellenar(TEXTO, v)
  });
}

function rellenar(txt, v) {
  return txt.replace(/\{\{(.+?)\}\}/g, function (todo, clave) {
    var k = clave.trim();
    return v[k] !== undefined ? v[k] : todo;   // si falta, se ve el marcador y salta a la vista
  });
}

// Sólo para la función de prueba. El envío real NUNCA usa estos valores.
var DE_PRUEBA = {
  "NOMBRE": "el diseñador", "NOMBRE_ACTIVIDAD": "Hackatón de Movilidad Eléctrica",
  "FECHA_NOTIFICACION": "28 de agosto", "LINK_TDR": "https://www.enlata.do/gew"
};

/** Pruébalo antes de activarlo: cámbiate el correo y ejecútalo a mano.
 *  ⚠️ Esta función usa datos de ejemplo. Que salga bien NO prueba que el envío real
 *  funcione: para eso, rellena el formulario tú mismo (paso 7 de COMO-ENVIAR.md). */
function prueba() {
  MailApp.sendEmail({
    to: "nombre@ejemplo.org",
    replyTo: "nombre@ejemplo.org",
    name: "Mesa de Articulación GEW 2026 · RD",
    subject: "[PRUEBA] " + rellenar(ASUNTO, DE_PRUEBA),
    htmlBody: rellenar(HTML, DE_PRUEBA),
    body: rellenar(TEXTO, DE_PRUEBA)
  });
}
