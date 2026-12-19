import base64, io, json, sys
import segno

LOGO = "data:image/jpeg;base64," + base64.b64encode(open("logo.jpg", "rb").read()).decode()
buf = io.BytesIO()
segno.make("https://viviameglio.com", error="m").save(buf, kind="svg", scale=6, dark="#0A0912", light=None, border=0, xmldecl=False, svgns=True)
QR = buf.getvalue().decode()

ICON = {
 "install": '<path d="M12 3v12m0 0l-4-4m4 4l4-4M5 19h14"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
 "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0114 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
 "doc": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
 "bell": '<path d="M6 16V11a6 6 0 0112 0v5l2 2H4z"/><path d="M10 21h4"/>',
 "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
 "map": '<path d="M9 4l-5 2v14l5-2 6 2 5-2V4l-5 2z"/><path d="M9 4v14M15 6v14"/>',
}
def ic(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'

L = {}
L["fr"] = dict(
 lang="fr", flag="Français",
 title="Guide du testeur", sub="Votre guide pour tester VivIAmeglio pendant 6 semaines",
 tag="L'application pour vivre avec une MICI, avec une première aide pour les moments d'urgence.",
 cover_note="Test fermé · Italie · 6 semaines",
 who="Créée par Hamza, qui vit lui-même avec la maladie de Crohn.",
 warn_t="Ce que VivIAmeglio n'est pas", warn="VivIAmeglio est un prototype en test fermé. Ce n'est pas un dispositif médical : elle ne pose pas de diagnostic, ne donne pas de conseils médicaux et ne remplace pas votre médecin. En cas d'urgence, appelez le numéro d'urgence de votre pays.",
 s1="Installer l'application", s1sub="2 minutes",
 open_link="Ouvrez le lien ou scannez le code", iphone="iPhone", iphone_s="Ouvrez le lien dans Safari → bouton Partager → « Sur l'écran d'accueil » → Ajouter.",
 android="Android", android_s="Ouvrez le lien dans Chrome → menu ⋮ → « Installer l'application » ou « Ajouter à l'écran d'accueil ».",
 then="Ouvrez ensuite VivIAmeglio depuis l'icône sur votre écran d'accueil.",
 s2="Créer votre compte", s2sub="et lire l'écran de consentement",
 s2_1="Créez votre compte avec votre e-mail et un mot de passe. Vous recevez un code de vérification par e-mail (regardez aussi les spams) : saisissez-le dans l'application.",
 s2_2="Ce test fermé est réservé aux adultes qui vivent en Italie. Vous le confirmez avec les cases ci-dessous.",
 s2_3="Cases obligatoires : données de santé, vous avez 18 ans ou plus, conditions d'utilisation. Sans elles, on ne peut pas entrer.",
 s2_4="Cases facultatives : témoignages anonymisés, recontact, nouvelles du lancement. Aucune n'est cochée d'avance et elles n'influencent pas l'accès. Vous pouvez les modifier à tout moment dans Confidentialité et données.",
 s3="Ce que vous pouvez faire",
 feats=[("pin","Maintenant","Le bouton « Toilettes les plus proches » ouvre l'itinéraire à pied. Votre position sert uniquement à la recherche et n'est pas enregistrée."),
        ("check","Aujourd'hui","Le bilan du jour en moins de 30 secondes, et « Dire à VIVIA » pour laisser une note dans votre journal, à la voix ou par écrit."),
        ("doc","Visite","Ajoutez la date de votre prochaine visite. VivIAmeglio prépare un résumé PDF pour le médecin. « Préparer la visite » pose quelques questions facultatives : les réponses restent sur votre téléphone et n'apparaissent que dans le PDF."),
        ("map","Carte","Toilettes publiques, lieux qui en ont probablement, autre zone, « Signaler des toilettes », notes et commentaires."),
        ("bell","Rappels","Traitement (avec la date de départ de votre choix, par exemple une injection toutes les 2 semaines) et rappel du bilan du soir.")],
 notif_t="Activer les notifications", notif="Elles ne fonctionnent que si l'application est sur l'écran d'accueil. Ouvrez Rappels, touchez « Activer les notifications » et acceptez la demande.",
 s4="Bon à savoir",
 know=[("Sur la carte","Les données viennent surtout d'OpenStreetMap : très bonnes dans certaines grandes villes, maigres ailleurs, surtout hors des centres. « Toilettes probables » n'est pas une garantie : le lieu peut être réservé aux clients. Si une information est fausse, dites-le dans un commentaire."),
       ("Commentaires publics","Les notes et commentaires sur les lieux sont visibles par les autres utilisateurs, sans votre vrai nom. N'y écrivez pas de données personnelles."),
       ("Vos données","Vous pouvez les exporter (JSON ou CSV) et supprimer votre compte avec tout ce que vous avez saisi, dans Confidentialité et données. Retirer le consentement revient à supprimer le compte. Les données sont hébergées sur l'infrastructure de la plateforme utilisée par VivIAmeglio, qui peut se trouver hors de l'UE : voir la politique de confidentialité."),
       ("Tout est facultatif","Saisissez seulement ce qui vous paraît utile.")],
 s5="Ce que nous attendons de vous", ask="Utilisez l'application quand elle vous est utile pendant 6 semaines. Dites-nous franchement ce qui ne marche pas, ce qui manque, ce qui est confus. Une phrase suffit.",
 contact="Contact", thanks="Merci d'être là.", page="Page")

L["en"] = dict(
 lang="en", flag="English",
 title="Tester guide", sub="Your guide to testing VivIAmeglio for 6 weeks",
 tag="The app for living with IBD, with a first answer for urgent moments.",
 cover_note="Closed test · Italy · 6 weeks",
 who="Built by Hamza, who lives with Crohn's disease himself.",
 warn_t="What VivIAmeglio is not", warn="VivIAmeglio is a prototype in a closed test. It is not a medical device: it does not diagnose, gives no medical advice and does not replace your doctor. In an emergency, call your country's emergency number.",
 s1="Install the app", s1sub="2 minutes",
 open_link="Open the link or scan the code", iphone="iPhone", iphone_s="Open the link in Safari → Share button → “Add to Home Screen” → Add.",
 android="Android", android_s="Open the link in Chrome → ⋮ menu → “Install app” or “Add to Home screen”.",
 then="Then open VivIAmeglio from the icon on your home screen.",
 s2="Create your account", s2sub="and read the consent screen",
 s2_1="Create your account with your email and a password. You will get a verification code by email (check spam too): type it into the app.",
 s2_2="This closed test is for adults who live in Italy. You confirm it with the boxes below.",
 s2_3="Required boxes: health data, you are 18 or older, terms of use. Without them you cannot enter.",
 s2_4="Optional boxes: anonymised testimonials, recontact, launch news. None is ticked in advance and they do not affect access. You can change them any time in Privacy and data.",
 s3="What you can do",
 feats=[("pin","Now","The “Nearest bathroom” button opens walking directions. Your position is used only for the search and is not saved."),
        ("check","Today","The daily check-in in under 30 seconds, and “Tell VIVIA” to leave a note in your diary by voice or text."),
        ("doc","Visit","Add the date of your next appointment. VivIAmeglio prepares a PDF summary for your doctor. “Prepare the visit” asks a few optional questions: the answers stay on your phone and appear only in the PDF."),
        ("map","Map","Public toilets, venues that may have one, another area, “Report a bathroom”, ratings and comments."),
        ("bell","Reminders","Medication (with a start date you choose, for example an injection every 2 weeks) and the evening check-in reminder.")],
 notif_t="Turn on notifications", notif="They only work if the app is on your home screen. Open Reminders, tap “Turn on notifications” and accept the request.",
 s4="Good to know",
 know=[("On the map","Data comes mostly from OpenStreetMap: very good in some big cities, thin elsewhere, especially outside centres. “Likely bathroom” is not a guarantee: it may be customers-only. If something is wrong, tell us in a comment."),
       ("Public comments","Place ratings and comments are visible to other users, without your real name. Do not write personal details in them."),
       ("Your data","You can export it (JSON or CSV) and delete your account with everything you entered, in Privacy and data. Withdrawing consent means deleting the account. Data is stored on the infrastructure of the platform VivIAmeglio runs on, which may be outside the EU: see the privacy notice."),
       ("Everything is optional","Enter only what feels useful.")],
 s5="What we ask of you", ask="Use the app when it is useful to you for 6 weeks. Tell us frankly what does not work, what is missing, what is confusing. One sentence is enough.",
 contact="Contact", thanks="Thank you for being part of this.", page="Page")

L["it"] = dict(
 lang="it", flag="Italiano",
 title="Guida per chi testa", sub="La tua guida per provare VivIAmeglio per 6 settimane",
 tag="L'app per convivere con una MICI, con una prima risposta per i momenti di urgenza.",
 cover_note="Test chiuso · Italia · 6 settimane",
 who="Creata da Hamza, che convive lui stesso con il morbo di Crohn.",
 warn_t="Cosa non è VivIAmeglio", warn="VivIAmeglio è un prototipo in test chiuso. Non è un dispositivo medico: non fa diagnosi, non dà consigli medici e non sostituisce il tuo medico. In caso di emergenza chiama il numero di emergenza del tuo paese (112 in Italia).",
 s1="Installa l'app", s1sub="2 minuti",
 open_link="Apri il link o inquadra il codice", iphone="iPhone", iphone_s="Apri il link in Safari → pulsante Condividi → «Aggiungi alla schermata Home» → Aggiungi.",
 android="Android", android_s="Apri il link in Chrome → menu ⋮ → «Installa app» oppure «Aggiungi a schermata Home».",
 then="Poi apri VivIAmeglio dall'icona sulla schermata Home.",
 s2="Crea il tuo account", s2sub="e leggi la schermata del consenso",
 s2_1="Crea l'account con la tua email e una password. Ti arriva un codice di verifica via email (controlla anche lo spam): inseriscilo nell'app.",
 s2_2="Questo test chiuso è riservato a maggiorenni che vivono in Italia. Lo confermi con le caselle qui sotto.",
 s2_3="Caselle obbligatorie: dati di salute, hai almeno 18 anni, termini del servizio. Senza queste non si entra.",
 s2_4="Caselle facoltative: testimonianze anonimizzate, ricontatto, novità sul lancio. Nessuna è spuntata in anticipo e non influiscono sull'accesso. Puoi cambiarle quando vuoi in Privacy e dati.",
 s3="Cosa puoi fare",
 feats=[("pin","Adesso","Il pulsante «Bagno più vicino» apre le indicazioni a piedi. La tua posizione serve solo per la ricerca e non viene salvata."),
        ("check","Oggi","Il check-in giornaliero in meno di 30 secondi, e «Racconta a VIVIA» per lasciare una nota nel diario, a voce o scritta."),
        ("doc","Visita","Aggiungi la data della prossima visita. VivIAmeglio prepara un riepilogo PDF per il medico. «Prepara la visita» fa alcune domande facoltative: le risposte restano sul tuo telefono e compaiono solo nel PDF."),
        ("map","Mappa","Bagni pubblici, locali che probabilmente ne hanno uno, un'altra zona, «Segnala un bagno», valutazioni e commenti."),
        ("bell","Promemoria","Terapia (con la data di partenza che scegli tu, per esempio un'iniezione ogni 2 settimane) e promemoria del check-in serale.")],
 notif_t="Attiva le notifiche", notif="Funzionano solo se l'app è sulla schermata Home. Apri Promemoria, tocca «Attiva le notifiche» e accetta la richiesta.",
 s4="Da sapere",
 know=[("Sulla mappa","I dati arrivano soprattutto da OpenStreetMap: ottimi in alcune grandi città, scarsi altrove, soprattutto fuori dai centri. «Probabile bagno» non è una garanzia: può essere riservato ai clienti. Se qualcosa è sbagliato, dillo in un commento."),
       ("Commenti pubblici","Valutazioni e commenti sui luoghi sono visibili agli altri utenti, senza il tuo vero nome. Non scriverci dati personali."),
       ("I tuoi dati","Puoi esportarli (JSON o CSV) e cancellare l'account con tutto ciò che hai inserito, in Privacy e dati. Revocare il consenso significa cancellare l'account. I dati sono ospitati sull'infrastruttura della piattaforma su cui gira VivIAmeglio, che può trovarsi fuori dall'UE: vedi l'informativa."),
       ("Tutto è facoltativo","Inserisci solo ciò che ti sembra utile.")],
 s5="Cosa ti chiediamo", ask="Usa l'app quando ti è utile per 6 settimane. Dicci con franchezza cosa non funziona, cosa manca, cosa è confuso. Basta una frase.",
 contact="Contatto", thanks="Grazie di esserci.", page="Pagina")

CSS = """
@page{size:A4;margin:0}
:root{--bg:#0A0912;--card:#151226;--lilac:#B7A0FF;--lilac-d:#7B4FD6;--coral:#FF7A66;--ink:#1B1530;--mut:#5E5876;--soft:#F5F2FC;--line:#E4DEF3}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:'Manrope',system-ui,sans-serif;color:var(--ink);font-size:10.6pt;line-height:1.5}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff;padding:16mm 16mm 18mm}
h1,h2,h3,.sora{font-family:'Sora','Manrope',sans-serif;letter-spacing:-.02em}
.cover{background:radial-gradient(120% 70% at 85% 0%,#2a1d54 0%,#0A0912 60%);color:#F4F1FF;padding:18mm 18mm;display:flex;flex-direction:column}
.cover .top{display:flex;align-items:center;gap:10px;font-weight:800;font-size:15pt;letter-spacing:-.02em}
.cover .top img{width:11mm;height:11mm;border-radius:3mm}
.cover .pill{margin-left:auto;font-size:8.5pt;font-weight:700;border:1px solid rgba(183,160,255,.4);color:var(--lilac);padding:4px 11px;border-radius:99px}
.cover .hero{margin-top:auto;margin-bottom:auto}
.cover .logo-big{width:46mm;height:46mm;border-radius:11mm;box-shadow:0 18px 60px rgba(123,79,214,.45);margin-bottom:12mm}
.cover h1{font-size:40pt;line-height:1.05;font-weight:800}
.cover h1 em{font-style:normal;color:var(--lilac)}
.cover .sub{margin-top:5mm;font-size:14pt;color:#D8CFF5;max-width:150mm}
.cover .tag{margin-top:6mm;font-size:10.5pt;color:#A99FCB;max-width:130mm}
.cover .foot{display:flex;align-items:flex-end;gap:8mm;border-top:1px solid rgba(183,160,255,.25);padding-top:7mm}
.cover .foot .qr{background:#fff;padding:3mm;border-radius:4mm;width:30mm;height:30mm}
.cover .foot .qr svg{width:100%;height:100%;display:block}
.cover .foot .l{font-size:9pt;color:#A99FCB}
.cover .foot .url{font-family:'Sora';font-weight:700;font-size:15pt;color:#fff;margin-top:1mm}
.cover .foot .who{margin-left:auto;text-align:right;font-size:9pt;color:#A99FCB;max-width:60mm}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--coral);margin-right:6px}
.head{display:flex;align-items:center;gap:8px;margin-bottom:9mm;color:var(--mut);font-size:8.5pt;font-weight:700}
.head img{width:7mm;height:7mm;border-radius:2mm}
.head b{color:var(--ink);font-family:'Sora';font-size:10pt}
.head .r{margin-left:auto}
.sec{margin-bottom:8mm}
.sec-t{display:flex;align-items:center;gap:10px;margin-bottom:4mm}
.num{width:9mm;height:9mm;border-radius:50%;background:var(--lilac-d);color:#fff;font-family:'Sora';font-weight:800;display:flex;align-items:center;justify-content:center;font-size:12pt;flex:none}
.sec-t h2{font-size:17pt;font-weight:800;line-height:1.1}
.sec-t small{display:block;font-family:'Manrope';font-size:9pt;font-weight:600;color:var(--mut);letter-spacing:0;margin-top:1px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.box{background:var(--soft);border:1px solid var(--line);border-radius:4mm;padding:5mm}
.box h3{font-size:11pt;font-weight:800;margin-bottom:1.5mm;display:flex;align-items:center;gap:6px}
.box p{font-size:10.6pt;color:#3a3354}
.ic{width:5mm;height:5mm;color:var(--lilac-d);flex:none}
.install{display:grid;grid-template-columns:38mm 1fr;gap:6mm;align-items:center;margin-bottom:5mm}
.install .qr{border:1px solid var(--line);border-radius:4mm;padding:3mm;background:#fff}
.install .qr svg{width:100%;display:block}
.install .u{font-family:'Sora';font-weight:800;font-size:15pt;color:var(--lilac-d);margin-bottom:2mm}
.steps li{list-style:none;display:flex;gap:3mm;margin-bottom:3mm;font-size:10.3pt}
.steps li i{flex:none;width:6.5mm;height:6.5mm;border-radius:50%;background:var(--lilac);color:var(--ink);font-style:normal;font-weight:800;font-size:9pt;display:flex;align-items:center;justify-content:center;margin-top:.5mm}
.warn{display:flex;gap:4mm;background:#FFF1EE;border:1px solid #FFD2CA;border-left:4px solid var(--coral);border-radius:3mm;padding:4.5mm 5mm;margin-top:6mm}
.warn h3{font-size:10.5pt;color:#B3402F;margin-bottom:1mm;font-weight:800}
.warn p{font-size:9.6pt;color:#5a2a22}
.feat{display:grid;grid-template-columns:13mm 1fr;gap:5mm;padding:6.5mm 0;border-bottom:1px solid var(--line)}
.feat:last-of-type{border-bottom:none}
.feat .b{width:13mm;height:13mm;border-radius:3.5mm;background:var(--soft);border:1px solid var(--line);display:flex;align-items:center;justify-content:center}
.feat .b .ic{width:6mm;height:6mm}
.feat h3{font-size:14pt;font-weight:800;margin-bottom:.5mm}
.feat p{font-size:11pt;color:#3a3354}
.tip{display:flex;gap:4mm;align-items:flex-start;background:var(--bg);color:#EDE8FF;border-radius:4mm;padding:6.5mm;margin-top:8mm}
.tip .ic{color:var(--lilac);width:7mm;height:7mm}
.tip h3{font-size:11pt;color:#fff;font-weight:800;margin-bottom:1mm}
.tip p{font-size:10.8pt;color:#CFC6EE}
.know{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-bottom:10mm}
.know .box{padding:7mm}.know .box h3{color:var(--lilac-d);font-size:12.5pt;margin-bottom:3mm}
.ask{background:linear-gradient(135deg,#2a1d54,#0A0912);color:#fff;border-radius:5mm;padding:10mm}
.ask h2{font-size:19pt;font-weight:800;margin-bottom:2mm}
.ask p{color:#D8CFF5;font-size:11.8pt}
.ask .c{display:flex;gap:4mm;margin-top:5mm;align-items:center;border-top:1px solid rgba(183,160,255,.25);padding-top:4mm;font-size:10pt}
.ask .c b{color:var(--lilac)}
.ask .th{margin-left:auto;font-family:'Sora';font-weight:700;color:var(--lilac)}
.pg{position:absolute;bottom:8mm;left:16mm;right:16mm;font-size:8pt;color:#9a93b3;display:flex}
.pg span:last-child{margin-left:auto}
"""

def page_head(d, n):
    return f'<div class="head"><img src="{LOGO}" alt=""><b>VivIAmeglio</b><span>· {d["title"]}</span><span class="r">{d["flag"]}</span></div>'

def build(d):
    feats = "".join(f'<div class="feat"><div class="b">{ic(i)}</div><div><h3>{t}</h3><p>{p}</p></div></div>' for i, t, p in d["feats"])
    know = "".join(f'<div class="box"><h3>{t}</h3><p>{p}</p></div>' for t, p in d["know"])
    html = f"""<!doctype html><html lang="{d['lang']}"><head><meta charset="utf-8"><title>VivIAmeglio — {d['title']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<section class="page cover">
 <div class="top"><img src="{LOGO}" alt="">VivIAmeglio<span class="pill">{d['cover_note']}</span></div>
 <div class="hero"><img class="logo-big" src="{LOGO}" alt="">
  <h1>{d['title'].split(' ',1)[0]} <em>{d['title'].split(' ',1)[1] if ' ' in d['title'] else ''}</em></h1>
  <p class="sub">{d['sub']}</p><p class="tag">{d['tag']}</p></div>
 <div class="foot"><div class="qr">{QR}</div><div><div class="l">{d['open_link']}</div><div class="url">viviameglio.com</div></div><div class="who"><span class="dot"></span>{d['who']}</div></div>
</section>

<section class="page">{page_head(d,1)}
 <div class="sec"><div class="sec-t"><div class="num">1</div><h2>{d['s1']}<small>{d['s1sub']}</small></h2></div>
  <div class="install"><div class="qr">{QR}</div><div><div class="u">viviameglio.com</div><p style="color:var(--mut);font-size:9.8pt">{d['open_link']}</p></div></div>
  <div class="cols"><div class="box"><h3>{ic('install')} {d['iphone']}</h3><p>{d['iphone_s']}</p></div><div class="box"><h3>{ic('install')} {d['android']}</h3><p>{d['android_s']}</p></div></div>
  <p style="margin-top:3.5mm;font-size:9.8pt;color:var(--mut)">{d['then']}</p></div>
 <div class="sec"><div class="sec-t"><div class="num">2</div><h2>{d['s2']}<small>{d['s2sub']}</small></h2></div>
  <ul class="steps"><li><i>1</i><span>{d['s2_1']}</span></li><li><i>2</i><span>{d['s2_2']}</span></li><li><i>3</i><span>{d['s2_3']}</span></li><li><i>4</i><span>{d['s2_4']}</span></li></ul></div>
 <div class="warn"><div><h3>{d['warn_t']}</h3><p>{d['warn']}</p></div></div>
 <div class="pg"><span>viviameglio.com</span><span>{d['page']} 2/4</span></div>
</section>

<section class="page">{page_head(d,2)}
 <div class="sec"><div class="sec-t"><div class="num">3</div><h2>{d['s3']}</h2></div>{feats}
  <div class="tip">{ic('bell')}<div><h3>{d['notif_t']}</h3><p>{d['notif']}</p></div></div></div>
 <div class="pg"><span>viviameglio.com</span><span>{d['page']} 3/4</span></div>
</section>

<section class="page">{page_head(d,3)}
 <div class="sec"><div class="sec-t"><div class="num">4</div><h2>{d['s4']}</h2></div><div class="know">{know}</div></div>
 <div class="ask"><h2>{d['s5']}</h2><p>{d['ask']}</p><div class="c"><span><b>{d['contact']}</b> · Hamza · cistaconsulting@gmail.com</span><span class="th">{d['thanks']}</span></div></div>
 <div class="pg"><span>viviameglio.com</span><span>{d['page']} 4/4</span></div>
</section>
</body></html>"""
    return html

for k, d in L.items():
    open(f"guide-{k}.html", "w", encoding="utf-8").write(build(d))
print("ok")
