/* Cavaier tracking page (served by the tracking service) */
(function () {
function init(root) {
  if (root.getAttribute('data-ready')) return;
  root.setAttribute('data-ready', '1');
  var T = {
    en: {eyebrow:'Order tracking', title:'Track your order', intro:'Enter your order number and the email address you used at checkout.', order_label:'Order number', email_label:'Email address', button:'Track order', not_found:"We couldn't find an order with these details. Check the order number and email address.", too_many:'Too many attempts. Please try again in a few minutes.', error:'Something went wrong. Please try again.', order:'Order', confirmed:'Confirmed', shipped:'Shipped', in_transit:'In transit', out_for_delivery:'Out for delivery', delivered:'Delivered', eta:'Expected delivery', shipment:'Shipment', waiting:'Being prepared', delayed:'Your parcel is delayed, but it is still on its way.', attempted_delivery:'The carrier tried to deliver your parcel.', ready_for_pickup:'Your parcel is ready for pickup.', cancelled:'This order has been cancelled.', to:'to', again:'Track another order', help:'Need help? Write to us:'},
    sv: {eyebrow:'Orderspårning', title:'Spåra din order', intro:'Ange ditt ordernummer och e-postadressen du använde i kassan.', order_label:'Ordernummer', email_label:'E-postadress', button:'Spåra order', not_found:'Vi hittade ingen order med de här uppgifterna. Kontrollera ordernumret och e-postadressen.', too_many:'För många försök. Försök igen om några minuter.', error:'Något gick fel. Försök igen.', order:'Order', confirmed:'Bekräftad', shipped:'Skickad', in_transit:'På väg', out_for_delivery:'Ute för leverans', delivered:'Levererad', eta:'Beräknad leverans', shipment:'Försändelse', waiting:'Förbereds', delayed:'Ditt paket är försenat, men det är fortfarande på väg.', attempted_delivery:'Transportören försökte leverera ditt paket.', ready_for_pickup:'Ditt paket finns att hämta.', cancelled:'Den här ordern har avbrutits.', to:'till', again:'Spåra en annan order', help:'Behöver du hjälp? Skriv till oss:'},
    da: {eyebrow:'Ordresporing', title:'Spor din ordre', intro:'Indtast dit ordrenummer og den e-mailadresse, du brugte ved betalingen.', order_label:'Ordrenummer', email_label:'E-mailadresse', button:'Spor ordre', not_found:'Vi kunne ikke finde en ordre med disse oplysninger. Tjek ordrenummeret og e-mailadressen.', too_many:'For mange forsøg. Prøv igen om et par minutter.', error:'Noget gik galt. Prøv igen.', order:'Ordre', confirmed:'Bekræftet', shipped:'Afsendt', in_transit:'På vej', out_for_delivery:'Ude til levering', delivered:'Leveret', eta:'Forventet levering', shipment:'Forsendelse', waiting:'Klargøres', delayed:'Din pakke er forsinket, men den er stadig på vej.', attempted_delivery:'Fragtfirmaet forsøgte at levere din pakke.', ready_for_pickup:'Din pakke er klar til afhentning.', cancelled:'Denne ordre er annulleret.', to:'til', again:'Spor en anden ordre', help:'Brug for hjælp? Skriv til os:'},
    nb: {eyebrow:'Ordresporing', title:'Spor bestillingen din', intro:'Skriv inn ordrenummeret og e-postadressen du brukte i kassen.', order_label:'Ordrenummer', email_label:'E-postadresse', button:'Spor bestilling', not_found:'Vi fant ingen bestilling med disse opplysningene. Sjekk ordrenummeret og e-postadressen.', too_many:'For mange forsøk. Prøv igjen om noen minutter.', error:'Noe gikk galt. Prøv igjen.', order:'Ordre', confirmed:'Bekreftet', shipped:'Sendt', in_transit:'På vei', out_for_delivery:'Ute for levering', delivered:'Levert', eta:'Forventet levering', shipment:'Forsendelse', waiting:'Klargjøres', delayed:'Pakken din er forsinket, men den er fortsatt på vei.', attempted_delivery:'Transportøren prøvde å levere pakken din.', ready_for_pickup:'Pakken din er klar til henting.', cancelled:'Denne bestillingen er kansellert.', to:'til', again:'Spor en annen bestilling', help:'Trenger du hjelp? Skriv til oss:'},
    fi: {eyebrow:'Tilauksen seuranta', title:'Seuraa tilaustasi', intro:'Anna tilausnumerosi ja sähköpostiosoite, jota käytit kassalla.', order_label:'Tilausnumero', email_label:'Sähköpostiosoite', button:'Seuraa tilausta', not_found:'Emme löytäneet tilausta näillä tiedoilla. Tarkista tilausnumero ja sähköpostiosoite.', too_many:'Liian monta yritystä. Yritä uudelleen muutaman minuutin kuluttua.', error:'Jokin meni vikaan. Yritä uudelleen.', order:'Tilaus', confirmed:'Vahvistettu', shipped:'Lähetetty', in_transit:'Matkalla', out_for_delivery:'Jakelussa', delivered:'Toimitettu', eta:'Arvioitu toimitus', shipment:'Lähetys', waiting:'Valmistellaan', delayed:'Pakettisi on myöhässä, mutta se on yhä matkalla.', attempted_delivery:'Kuljetusyhtiö yritti toimittaa pakettisi.', ready_for_pickup:'Pakettisi on noudettavissa.', cancelled:'Tämä tilaus on peruttu.', to:'kohteeseen', again:'Seuraa toista tilausta', help:'Tarvitsetko apua? Kirjoita meille:'},
    de: {eyebrow:'Sendungsverfolgung', title:'Bestellung verfolgen', intro:'Gib deine Bestellnummer und die E-Mail-Adresse ein, die du beim Bezahlen verwendet hast.', order_label:'Bestellnummer', email_label:'E-Mail-Adresse', button:'Bestellung verfolgen', not_found:'Wir konnten keine Bestellung mit diesen Angaben finden. Prüfe die Bestellnummer und die E-Mail-Adresse.', too_many:'Zu viele Versuche. Bitte versuche es in ein paar Minuten erneut.', error:'Etwas ist schiefgelaufen. Bitte versuche es erneut.', order:'Bestellung', confirmed:'Bestätigt', shipped:'Versendet', in_transit:'Unterwegs', out_for_delivery:'In Zustellung', delivered:'Zugestellt', eta:'Voraussichtliche Zustellung', shipment:'Sendung', waiting:'Wird vorbereitet', delayed:'Dein Paket verspätet sich, ist aber weiterhin unterwegs.', attempted_delivery:'Der Zusteller hat versucht, dein Paket zuzustellen.', ready_for_pickup:'Dein Paket liegt zur Abholung bereit.', cancelled:'Diese Bestellung wurde storniert.', to:'nach', again:'Andere Bestellung verfolgen', help:'Brauchst du Hilfe? Schreib uns:'},
    nl: {eyebrow:'Bestelling volgen', title:'Volg je bestelling', intro:'Vul je bestelnummer in en het e-mailadres dat je bij het afrekenen hebt gebruikt.', order_label:'Bestelnummer', email_label:'E-mailadres', button:'Bestelling volgen', not_found:'We konden geen bestelling met deze gegevens vinden. Controleer het bestelnummer en het e-mailadres.', too_many:'Te veel pogingen. Probeer het over een paar minuten opnieuw.', error:'Er ging iets mis. Probeer het opnieuw.', order:'Bestelling', confirmed:'Bevestigd', shipped:'Verzonden', in_transit:'Onderweg', out_for_delivery:'Wordt bezorgd', delivered:'Bezorgd', eta:'Verwachte bezorging', shipment:'Zending', waiting:'Wordt voorbereid', delayed:'Je pakket is vertraagd, maar is nog steeds onderweg.', attempted_delivery:'De vervoerder heeft geprobeerd je pakket te bezorgen.', ready_for_pickup:'Je pakket ligt klaar om op te halen.', cancelled:'Deze bestelling is geannuleerd.', to:'naar', again:'Een andere bestelling volgen', help:'Hulp nodig? Schrijf ons:'},
    fr: {eyebrow:'Suivi de commande', title:'Suivre ma commande', intro:"Saisis ton numéro de commande et l'adresse e-mail utilisée lors du paiement.", order_label:'Numéro de commande', email_label:'Adresse e-mail', button:'Suivre la commande', not_found:"Nous n'avons trouvé aucune commande avec ces informations. Vérifie le numéro de commande et l'adresse e-mail.", too_many:'Trop de tentatives. Réessaie dans quelques minutes.', error:"Une erreur s'est produite. Réessaie.", order:'Commande', confirmed:'Confirmée', shipped:'Expédiée', in_transit:'En transit', out_for_delivery:'En cours de livraison', delivered:'Livrée', eta:'Livraison prévue', shipment:'Envoi', waiting:'En préparation', delayed:'Ton colis a du retard, mais il est toujours en route.', attempted_delivery:'Le transporteur a tenté de livrer ton colis.', ready_for_pickup:'Ton colis est prêt à être retiré.', cancelled:'Cette commande a été annulée.', to:'à', again:'Suivre une autre commande', help:"Besoin d'aide ? Écris-nous :"},
    es: {eyebrow:'Seguimiento del pedido', title:'Sigue tu pedido', intro:'Introduce tu número de pedido y el correo electrónico que usaste al pagar.', order_label:'Número de pedido', email_label:'Correo electrónico', button:'Seguir pedido', not_found:'No encontramos ningún pedido con estos datos. Revisa el número de pedido y el correo electrónico.', too_many:'Demasiados intentos. Vuelve a intentarlo en unos minutos.', error:'Algo salió mal. Vuelve a intentarlo.', order:'Pedido', confirmed:'Confirmado', shipped:'Enviado', in_transit:'En camino', out_for_delivery:'En reparto', delivered:'Entregado', eta:'Entrega prevista', shipment:'Envío', waiting:'En preparación', delayed:'Tu paquete lleva retraso, pero sigue en camino.', attempted_delivery:'El transportista intentó entregar tu paquete.', ready_for_pickup:'Tu paquete está listo para recoger.', cancelled:'Este pedido se ha cancelado.', to:'a', again:'Seguir otro pedido', help:'¿Necesitas ayuda? Escríbenos:'},
    it: {eyebrow:"Tracciamento dell'ordine", title:'Traccia il tuo ordine', intro:"Inserisci il numero d'ordine e l'indirizzo email usato al pagamento.", order_label:"Numero d'ordine", email_label:'Indirizzo email', button:'Traccia ordine', not_found:"Non abbiamo trovato nessun ordine con questi dati. Controlla il numero d'ordine e l'indirizzo email.", too_many:'Troppi tentativi. Riprova tra qualche minuto.', error:'Qualcosa è andato storto. Riprova.', order:'Ordine', confirmed:'Confermato', shipped:'Spedito', in_transit:'In transito', out_for_delivery:'In consegna', delivered:'Consegnato', eta:'Consegna prevista', shipment:'Spedizione', waiting:'In preparazione', delayed:'Il tuo pacco è in ritardo, ma è ancora in viaggio.', attempted_delivery:'Il corriere ha tentato di consegnare il tuo pacco.', ready_for_pickup:'Il tuo pacco è pronto per il ritiro.', cancelled:'Questo ordine è stato annullato.', to:'a', again:'Traccia un altro ordine', help:'Serve aiuto? Scrivici:'},
    pl: {eyebrow:'Śledzenie zamówienia', title:'Śledź swoje zamówienie', intro:'Wpisz numer zamówienia i adres e-mail użyty przy płatności.', order_label:'Numer zamówienia', email_label:'Adres e-mail', button:'Śledź zamówienie', not_found:'Nie znaleźliśmy zamówienia z tymi danymi. Sprawdź numer zamówienia i adres e-mail.', too_many:'Zbyt wiele prób. Spróbuj ponownie za kilka minut.', error:'Coś poszło nie tak. Spróbuj ponownie.', order:'Zamówienie', confirmed:'Potwierdzone', shipped:'Wysłane', in_transit:'W drodze', out_for_delivery:'W doręczeniu', delivered:'Doręczone', eta:'Przewidywana dostawa', shipment:'Przesyłka', waiting:'W przygotowaniu', delayed:'Twoja paczka jest opóźniona, ale nadal jest w drodze.', attempted_delivery:'Kurier próbował doręczyć Twoją paczkę.', ready_for_pickup:'Twoja paczka czeka na odbiór.', cancelled:'To zamówienie zostało anulowane.', to:'do', again:'Śledź inne zamówienie', help:'Potrzebujesz pomocy? Napisz do nas:'},
    pt: {eyebrow:'Seguimento da encomenda', title:'Segue a tua encomenda', intro:'Introduz o número da encomenda e o e-mail que usaste no pagamento.', order_label:'Número da encomenda', email_label:'E-mail', button:'Seguir encomenda', not_found:'Não encontrámos nenhuma encomenda com estes dados. Verifica o número da encomenda e o e-mail.', too_many:'Demasiadas tentativas. Tenta novamente dentro de alguns minutos.', error:'Algo correu mal. Tenta novamente.', order:'Encomenda', confirmed:'Confirmada', shipped:'Enviada', in_transit:'Em trânsito', out_for_delivery:'Em distribuição', delivered:'Entregue', eta:'Entrega prevista', shipment:'Envio', waiting:'Em preparação', delayed:'A tua encomenda está atrasada, mas continua a caminho.', attempted_delivery:'A transportadora tentou entregar a tua encomenda.', ready_for_pickup:'A tua encomenda está pronta para levantamento.', cancelled:'Esta encomenda foi cancelada.', to:'para', again:'Seguir outra encomenda', help:'Precisas de ajuda? Escreve-nos:'},
    ar: {eyebrow:'تتبع الطلب', title:'تتبع طلبك', intro:'أدخل رقم طلبك والبريد الإلكتروني الذي استخدمته عند الدفع.', order_label:'رقم الطلب', email_label:'البريد الإلكتروني', button:'تتبع الطلب', not_found:'لم نعثر على طلب بهذه البيانات. تحقق من رقم الطلب والبريد الإلكتروني.', too_many:'محاولات كثيرة جدًا. حاول مرة أخرى بعد بضع دقائق.', error:'حدث خطأ ما. حاول مرة أخرى.', order:'الطلب', confirmed:'تم التأكيد', shipped:'تم الشحن', in_transit:'في الطريق', out_for_delivery:'خرج للتوصيل', delivered:'تم التوصيل', eta:'التوصيل المتوقع', shipment:'الشحنة', waiting:'قيد التجهيز', delayed:'طردك متأخر، لكنه لا يزال في الطريق.', attempted_delivery:'حاولت شركة الشحن توصيل طردك.', ready_for_pickup:'طردك جاهز للاستلام.', cancelled:'تم إلغاء هذا الطلب.', to:'إلى', again:'تتبع طلبًا آخر', help:'تحتاج إلى مساعدة؟ راسلنا:'},
    he: {eyebrow:'מעקב הזמנה', title:'מעקב אחר ההזמנה שלך', intro:'הזינו את מספר ההזמנה ואת כתובת האימייל שבה השתמשתם בתשלום.', order_label:'מספר הזמנה', email_label:'כתובת אימייל', button:'מעקב הזמנה', not_found:'לא מצאנו הזמנה עם הפרטים האלה. בדקו את מספר ההזמנה ואת כתובת האימייל.', too_many:'יותר מדי ניסיונות. נסו שוב בעוד כמה דקות.', error:'משהו השתבש. נסו שוב.', order:'הזמנה', confirmed:'אושרה', shipped:'נשלחה', in_transit:'בדרך', out_for_delivery:'יצאה למסירה', delivered:'נמסרה', eta:'מסירה משוערת', shipment:'משלוח', waiting:'בהכנה', delayed:'החבילה שלך מתעכבת, אבל היא עדיין בדרך.', attempted_delivery:'חברת המשלוחים ניסתה למסור את החבילה שלך.', ready_for_pickup:'החבילה שלך מוכנה לאיסוף.', cancelled:'ההזמנה הזו בוטלה.', to:'אל', again:'מעקב אחר הזמנה אחרת', help:'צריכים עזרה? כתבו לנו:'},
    ja: {eyebrow:'注文の追跡', title:'ご注文の追跡', intro:'注文番号と、お支払い時に使用したメールアドレスを入力してください。', order_label:'注文番号', email_label:'メールアドレス', button:'注文を追跡', not_found:'この情報に一致する注文が見つかりませんでした。注文番号とメールアドレスをご確認ください。', too_many:'試行回数が多すぎます。数分後にもう一度お試しください。', error:'エラーが発生しました。もう一度お試しください。', order:'注文', confirmed:'確認済み', shipped:'発送済み', in_transit:'輸送中', out_for_delivery:'配達中', delivered:'配達完了', eta:'お届け予定', shipment:'配送', waiting:'準備中', delayed:'お荷物に遅れが出ていますが、引き続き配送中です。', attempted_delivery:'配送業者がお荷物の配達を試みました。', ready_for_pickup:'お荷物の受け取り準備ができています。', cancelled:'このご注文はキャンセルされました。', to:'お届け先:', again:'別の注文を追跡', help:'お困りですか?こちらまでご連絡ください:'},
    zh: {eyebrow:'訂單追蹤', title:'追蹤你的訂單', intro:'請輸入訂單編號和結帳時使用的電子郵件地址。', order_label:'訂單編號', email_label:'電子郵件地址', button:'追蹤訂單', not_found:'找不到符合這些資料的訂單。請檢查訂單編號和電子郵件地址。', too_many:'嘗試次數過多,請幾分鐘後再試。', error:'發生錯誤,請再試一次。', order:'訂單', confirmed:'已確認', shipped:'已出貨', in_transit:'運送中', out_for_delivery:'派送中', delivered:'已送達', eta:'預計送達', shipment:'貨件', waiting:'準備中', delayed:'你的包裹延誤了,但仍在運送途中。', attempted_delivery:'物流公司曾嘗試投遞你的包裹。', ready_for_pickup:'你的包裹已可領取。', cancelled:'此訂單已取消。', to:'寄往', again:'追蹤其他訂單', help:'需要協助?請寫信給我們:'},
    th: {eyebrow:'ติดตามคำสั่งซื้อ', title:'ติดตามคำสั่งซื้อของคุณ', intro:'กรอกหมายเลขคำสั่งซื้อและอีเมลที่ใช้ตอนชำระเงิน', order_label:'หมายเลขคำสั่งซื้อ', email_label:'อีเมล', button:'ติดตามคำสั่งซื้อ', not_found:'ไม่พบคำสั่งซื้อที่ตรงกับข้อมูลนี้ โปรดตรวจสอบหมายเลขคำสั่งซื้อและอีเมล', too_many:'ลองหลายครั้งเกินไป โปรดลองอีกครั้งในอีกไม่กี่นาที', error:'เกิดข้อผิดพลาด โปรดลองอีกครั้ง', order:'คำสั่งซื้อ', confirmed:'ยืนยันแล้ว', shipped:'จัดส่งแล้ว', in_transit:'ระหว่างขนส่ง', out_for_delivery:'กำลังนำส่ง', delivered:'จัดส่งสำเร็จ', eta:'คาดว่าจะได้รับ', shipment:'การจัดส่ง', waiting:'กำลังเตรียม', delayed:'พัสดุของคุณล่าช้า แต่ยังอยู่ระหว่างทาง', attempted_delivery:'บริษัทขนส่งพยายามนำส่งพัสดุของคุณแล้ว', ready_for_pickup:'พัสดุของคุณพร้อมให้รับแล้ว', cancelled:'คำสั่งซื้อนี้ถูกยกเลิกแล้ว', to:'ถึง', again:'ติดตามคำสั่งซื้ออื่น', help:'ต้องการความช่วยเหลือ? เขียนถึงเรา:'},
    id: {eyebrow:'Lacak pesanan', title:'Lacak pesananmu', intro:'Masukkan nomor pesanan dan alamat email yang kamu gunakan saat pembayaran.', order_label:'Nomor pesanan', email_label:'Alamat email', button:'Lacak pesanan', not_found:'Kami tidak menemukan pesanan dengan data ini. Periksa nomor pesanan dan alamat email.', too_many:'Terlalu banyak percobaan. Coba lagi dalam beberapa menit.', error:'Terjadi kesalahan. Coba lagi.', order:'Pesanan', confirmed:'Dikonfirmasi', shipped:'Dikirim', in_transit:'Dalam perjalanan', out_for_delivery:'Sedang diantar', delivered:'Terkirim', eta:'Perkiraan tiba', shipment:'Pengiriman', waiting:'Sedang disiapkan', delayed:'Paketmu terlambat, tetapi masih dalam perjalanan.', attempted_delivery:'Kurir sudah mencoba mengantar paketmu.', ready_for_pickup:'Paketmu siap diambil.', cancelled:'Pesanan ini telah dibatalkan.', to:'ke', again:'Lacak pesanan lain', help:'Butuh bantuan? Tulis ke kami:'}
  };
  var lang = (root.getAttribute('data-lang') || 'en').toLowerCase();
  var key = lang === 'no' ? 'nb' : lang.slice(0, 2);
  var t = T[key] || T.en;
  var locale = lang === 'no' ? 'nb' : lang;

  root.querySelectorAll('[data-t]').forEach(function (el) { el.textContent = t[el.getAttribute('data-t')] || ''; });
  var api = (root.getAttribute('data-api') || '').replace(/\/+$/, '');
  var form = root.querySelector('.cvt__form');
  var msg = root.querySelector('.cvt__msg');
  var btn = root.querySelector('.cvt__btn');
  var out = root.querySelector('.cvt__result');
  var STAGES = ['confirmed', 'shipped', 'in_transit', 'out_for_delivery', 'delivered'];

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function day(iso) {
    if (!iso) return '';
    try { return new Date(iso).toLocaleDateString(locale, { day: 'numeric', month: 'short' }); } catch (e) { return iso.slice(0, 10); }
  }
  function country(code) {
    try { return new Intl.DisplayNames([locale], { type: 'region' }).of(code); } catch (e) { return code; }
  }
  function items(list) {
    return '<div class="cvt__items">' + list.map(function (i) {
      return '<div class="cvt__item">' + (i.image ? '<img src="' + esc(i.image) + '" alt="" loading="lazy">' : '<img alt="">') +
        '<p>' + esc(i.title) + (i.variant ? ' · ' + esc(i.variant) : '') + (i.qty > 1 ? ' × ' + i.qty : '') + '</p></div>';
    }).join('') + '</div>';
  }
  function render(d) {
    var html = '<div class="cvt__head"><span class="cvt__order">' + esc(t.order) + ' ' + esc(d.order) + '</span>' +
      '<button type="button" class="cvt__again">' + esc(t.again) + '</button></div>';
    if (d.cancelled) {
      html += '<p class="cvt__now">' + esc(t.cancelled) + '</p>';
    } else {
      var many = d.shipments.length > 1;
      d.shipments.forEach(function (s, n) {
        var idx = STAGES.indexOf(s.current);
        html += '<div class="cvt__ship">' + (many ? '<p class="cvt__sub">' + esc(t.shipment) + ' ' + (n + 1) + '</p>' : '') +
          '<p class="cvt__now">' + esc(t[s.current]) + '</p>' +
          (s.eta ? '<p class="cvt__eta">' + esc(t.eta) + ': ' + esc(day(s.eta)) + '</p>' :
            (d.city ? '<p class="cvt__eta">' + esc(t.to) + ' ' + esc(d.city) + (d.country ? ', ' + esc(country(d.country)) : '') + '</p>' : '')) +
          (s.flag && t[s.flag] ? '<p class="cvt__flag">' + esc(t[s.flag]) + '</p>' : '') +
          '<ol class="cvt__steps">' + STAGES.map(function (st, i) {
            return '<li class="cvt__step' + (i <= idx ? ' is-done' : '') + '"><b>0' + (i + 1) + '</b>' + esc(t[st]) +
              (s.dates[st] ? '<small>' + esc(day(s.dates[st])) + '</small>' : '') + '</li>';
          }).join('') + '</ol>' + items(s.items) + '</div>';
      });
      if (d.waiting && d.waiting.length) {
        html += '<div class="cvt__ship"><p class="cvt__sub">' + esc(t.waiting) + '</p>' +
          (d.shipments.length ? '' : '<ol class="cvt__steps">' + STAGES.map(function (st, i) {
            return '<li class="cvt__step' + (i === 0 ? ' is-done' : '') + '"><b>0' + (i + 1) + '</b>' + esc(t[st]) +
              (i === 0 ? '<small>' + esc(day(d.placed)) + '</small>' : '') + '</li>';
          }).join('') + '</ol>') + items(d.waiting) + '</div>';
      }
    }
    out.innerHTML = html;
    out.hidden = false;
    form.hidden = true;
    out.querySelector('.cvt__again').addEventListener('click', function () {
      out.hidden = true; form.hidden = false; msg.textContent = '';
      if (history.replaceState) history.replaceState(null, '', location.pathname);
    });
  }
  function ask(body) {
    btn.disabled = true; msg.textContent = '';
    return fetch(api + '/lookup', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) {
        if (r.status === 200) return r.json().then(render);
        msg.textContent = r.status === 404 ? t.not_found : r.status === 429 ? t.too_many : t.error;
      })
      .catch(function () { msg.textContent = t.error; })
      .then(function () { btn.disabled = false; });
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var o = form.order.value.replace(/\D/g, ''), m = form.email.value.trim();
    if (!o || m.indexOf('@') < 1) { msg.textContent = t.not_found; return; }
    ask({ order: o, email: m });
  });
  var q = new URLSearchParams(location.search);
  if (q.get('o')) form.order.value = q.get('o').replace(/\D/g, '');
  if (q.get('o') && q.get('t')) ask({ order: q.get('o'), token: q.get('t') });
}
document.querySelectorAll('.cvt').forEach(init);
})();
