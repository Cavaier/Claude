import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

// Documents (diamond certificates, jewellery report cards) for one order.
// The tracking service writes them to the order metafield order_documents.account_docs.

const LOGOS = {
  IGI: 'https://cdn.shopify.com/s/files/1/1003/8460/4491/files/igi-logo.png?v=1790707504',
  GIA: 'https://cdn.shopify.com/s/files/1/1003/8460/4491/files/gia-logo.png?v=1791659951',
  HRD: 'https://cdn.shopify.com/s/files/1/1003/8460/4491/files/hrd-antwerp-logo.png?v=1790707732',
};
const VERIFY = {
  IGI: {site: 'igi.org', url: (n) => `https://www.igi.org/verify-your-report/?r=${encodeURIComponent(n)}`},
  GIA: {site: 'gia.edu', url: (n) => `https://www.gia.edu/report-check?reportno=${encodeURIComponent(n)}`},
  HRD: {site: 'hrdantwerp.com', url: () => 'https://my.hrdantwerp.com/'},
};

export default async () => {
  render(<Extension />, document.body);
};

function parseDocs(v) {
  try {
    const list = typeof v === 'string' ? JSON.parse(v) : v;
    return Array.isArray(list) ? list.filter((d) => d && d.url) : [];
  } catch (e) {
    return [];
  }
}

// Fallback: read the same order metafield through the Customer Account API.
async function fetchDocs() {
  const id = shopify.order?.value?.id;
  if (!id) return [];
  const res = await fetch('shopify://customer-account/api/2026-10/graphql.json', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      query: 'query($id:ID!){order(id:$id){metafield(namespace:"order_documents",key:"account_docs"){value}}}',
      variables: {id},
    }),
  });
  const json = await res.json();
  return parseDocs(json?.data?.order?.metafield?.value);
}

function readDocs() {
  const entries = shopify.appMetafields.value || [];
  const entry = entries.find(
    (e) => e.target?.type === 'order' && e.metafield?.namespace === 'order_documents' && e.metafield?.key === 'account_docs',
  );
  return entry ? parseDocs(entry.metafield.value) : [];
}

function Extension() {
  const t = (k, o) => shopify.i18n.translate(k, o);
  const local = readDocs();
  const [remote, setRemote] = useState([]);
  useEffect(() => {
    if (local.length) return;
    fetchDocs().then(setRemote).catch(() => setRemote([]));
  }, []);
  const docs = local.length ? local : remote;
  if (!docs.length) return null;
  return (
    <s-section heading={t('heading')}>
      <s-stack direction="block" gap="base">
        {docs.map((d, i) => (
          <DocumentCard key={i} doc={d} t={t} last={i === docs.length - 1} />
        ))}
      </s-stack>
    </s-section>
  );
}

function carat(c, t) {
  const n = Number(c);
  if (!n) return '';
  return `${n.toFixed(2).replace('.', t('decimal'))} ct`;
}

function DocumentCard({doc, t, last}) {
  const lab = (doc.lab || '').toUpperCase();
  const title = doc.kind === 'jewellery_report' ? t('jewellery_report') : t('certificate');
  const shapeKey = String(doc.shape || '').toLowerCase();
  let shape = '';
  if (shapeKey) {
    const translated = t(`shape.${shapeKey}`);
    shape = translated && !translated.startsWith('shape.') ? translated : '';
  }
  const parts = [
    carat(doc.carat, t),
    shape,
    doc.lab_grown === true ? t('lab_grown') : doc.lab_grown === false ? t('natural') : '',
    doc.colour || '',
    doc.clarity || '',
  ].filter(Boolean);
  const numberLine = doc.number && lab ? t('number', {lab, number: doc.number}) : doc.number || '';
  const preview = doc.preview || LOGOS[lab];
  const verify = VERIFY[lab];

  return (
    <s-stack direction="block" gap="base">
      <s-grid gridTemplateColumns="96px 1fr" gap="base" alignItems="center">
        <s-box inlineSize="96px">
          {preview ? (
            <s-image
              src={preview}
              alt={lab || title}
              aspectRatio={doc.preview ? 0.77 : 1}
              objectFit={doc.preview ? 'cover' : 'contain'}
              borderRadius="base"
              border="base"
              inlineSize="fill"
            />
          ) : null}
        </s-box>
        <s-stack direction="block" gap="small-200">
          <s-heading>{title}</s-heading>
          {numberLine ? <s-text>{numberLine}</s-text> : null}
          {parts.length ? <s-text color="subdued">{parts.join(' · ')}</s-text> : null}
        </s-stack>
      </s-grid>
      <s-stack direction="inline" gap="small-200">
        <s-button href={doc.url} target="_blank" variant="primary">
          {doc.pdf ? t('download_pdf') : t('download')}
        </s-button>
        {doc.number && verify ? (
          <s-button href={verify.url(doc.number)} target="_blank" variant="secondary">
            {t('verify', {site: verify.site})}
          </s-button>
        ) : null}
      </s-stack>
      {last ? null : <s-divider />}
    </s-stack>
  );
}
