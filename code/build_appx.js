const fs = require('fs');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType, ImageRun, BorderStyle, HeadingLevel, PageOrientation, ExternalHyperlink } = D;
const F = 'Times New Roman';
const S = JSON.parse(fs.readFileSync('sizes.json'));
const DASH = 'https://codeopsdynamics.github.io/freshworks-customer-health/';
const styles = { default: { document: { run: { font: F, size: 24 } } }, paragraphStyles: [
  { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: F, size: 28, bold: true, color: '0B2B5C' }, paragraph: { spacing: { before: 160, after: 80 }, keepNext: true, outlineLevel: 0 } },
  { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: F, size: 25, bold: true, color: '8B4513' }, paragraph: { spacing: { before: 160, after: 40 }, keepNext: true, outlineLevel: 1 } }] };
const P = (t, o = {}) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 100, line: 360 }, children: [new TextRun({ text: t, font: F, ...o })] });

// ---- 3.5 dashboard insights
const vis = [
  ['fig/nrr.png', '1. NRR by segment', 'Only mid-market expands (126.4%); SMB (98.1%) and enterprise (96.9%) are below 100%. The book reaches 104% only because mid-market expansion offsets enterprise contraction, so protecting enterprise renewals is the fastest way to lift NRR.'],
  ['fig/zones.png', '2. Health zones by segment', 'Of 92 active accounts, 49 are green, 34 yellow and 9 red. SMB has the most at-risk accounts (6 red, 20 yellow), which supports a digital, tech-touch playbook for SMB rather than named CSMs.'],
  ['fig/oei.png', '3. Onboarding index by renewal outcome', 'Churned (39.1) and contracted (41.8) customers had far weaker onboarding than customers who expanded (75.2). Onboarding quality is a leading indicator of renewal, so it is worth fixing in the first 90 days.'],
  ['fig/value.png', '4. Customer value by segment (Step 3)', 'Expected value rises steeply with size (SMB 4, enterprise 59) while experienced value rises much less, so enterprises have the biggest gap between what they committed to and what they get.'],
  ['fig/tickets.png', '5. Support tickets by category and segment', 'Onboarding/configuration and how-to questions dominate, but 140 integration and 163 bug tickets show that product stability and integrations are a goal in every segment.'],
  ['fig/scatter.png', '6. Health score against ARR', 'Most red accounts are small, but FW-C100 ($746k) and FW-C091 ($323k) sit in the warning zones with high ARR; these are where named-CSM time protects the most revenue.'],
];
const visChildren = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: 'Appendix 3.5 – Dashboard: six visual insights', font: F })] }),
  new Paragraph({ spacing: { after: 160 }, children: [new TextRun({ text: 'Live interactive version: ', font: F, bold: true }), new ExternalHyperlink({ link: DASH, children: [new TextRun({ text: DASH, style: 'Hyperlink', font: F })] }), new TextRun({ text: '. Charts below use the default model (balanced weights, green ≥ 70, red < 50).', font: F })] }),
  ...vis.flatMap(([f, t, ins]) => {
    const w = 5.6 * 96, h = w * S[f].h / S[f].w;
    return [new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, font: F })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, children: [new ImageRun({ type: 'png', data: fs.readFileSync(f), transformation: { width: w, height: h }, altText: { title: t, description: t, name: t } })] }),
      P('Insight: ' + ins)];
  }),
];

// ---- 3.6 Step 6 table
const s6 = JSON.parse(fs.readFileSync('step6.json'));
const bd = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' }, borders = { top: bd, bottom: bd, left: bd, right: bd };
const cw = [1800, 2300, 2700, 3300, 2400, 2178];
const cell = (t, w, head) => new TableCell({ borders, width: { size: w, type: WidthType.DXA }, margins: { top: 50, bottom: 50, left: 80, right: 80 },
  shading: head ? { type: ShadingType.CLEAR, fill: '0B2B5C' } : undefined,
  children: String(t || '').split('\n').map(l => new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: l, font: F, size: 18, bold: head, color: head ? 'FFFFFF' : undefined })] })) });
const keys = ['cust', 'facts', 'diag', 'inter', 'play', 'metric'];
const t6 = new Table({ width: { size: cw.reduce((a, b) => a + b), type: WidthType.DXA }, columnWidths: cw,
  rows: s6.map((r, i) => new TableRow({ tableHeader: i === 0, cantSplit: i > 0, children: keys.map((k, j) => cell(r[k], cw[j], i === 0)) })) });
const s6Children = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: 'Appendix 3.6 – Step 6 strategy for yellow and red customers (written without AI)', font: F })] }),
  new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: 'Himanshu Rai (XW013-25). Facts come from the dataset; every diagnosis, intervention, playbook and target is my own. Green-zone plan (FW-C096 Granite Cloud): published case study and reference/referral programme, cross-sell at the next QBR; track reference-influenced pipeline/ARR, reference calls or referrals, NPS ≥ 9 sustained and multi-product expansion ARR. Phase 2 for all at-risk accounts (days 60–90): feature-adoption workshops and a QBR with updated ROI, then a CSAT/NPS re-survey.', font: F, size: 20 })] }),
  t6,
];

const pb = { style: BorderStyle.DOUBLE, size: 6, color: '2E8B57', space: 24 };
const borders2 = { pageBorderTop: pb, pageBorderBottom: pb, pageBorderLeft: pb, pageBorderRight: pb };
function frame(land) { const E = 914400; return new ImageRun({ type: 'png', data: fs.readFileSync(land ? 'fig/frame_land.png' : 'fig/frame.png'),
  transformation: land ? { width: 10.85 * 96, height: 7.77 * 96 } : { width: 6.94 * 96, height: 11.13 * 96 }, altText: { title: 'page border', description: 'page border', name: 'frame' },
  floating: { horizontalPosition: { relative: D.HorizontalPositionRelativeFrom.PAGE, offset: Math.round((land ? 0.42 : 0.667) * E) }, verticalPosition: { relative: D.VerticalPositionRelativeFrom.PAGE, offset: Math.round((land ? 0.25 : 0.28) * E) },
    behindDocument: true, allowOverlap: true, wrap: { type: D.TextWrappingType.NONE } } }); }
const mkHdr = land => new D.Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [frame(land), new TextRun({ text: 'LCSAI | Customer Success Research Report – Appendices', italics: true, font: F, size: 18, color: '1F4E9C' })] })] });
const hdr = new D.Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'LCSAI | Customer Success Research Report – Appendices', italics: true, font: F, size: 18, color: '1F4E9C' })] })] });
const ftr = new D.Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Himanshu Rai  |  XW013-25  |  Page ', font: F, size: 18, color: '444444' }), new TextRun({ children: [D.PageNumber.CURRENT], font: F, size: 18, color: '444444' })] })] });
const portrait = { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1200, left: 1440, right: 1440, header: 560, footer: 520 } } };
const land = { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080, header: 500, footer: 480 } } };
Promise.all([
  Packer.toBuffer(new Document({ styles, sections: [{ properties: portrait, headers: { default: mkHdr(false) }, footers: { default: ftr }, children: visChildren }] })).then(b => fs.writeFileSync('3.5_Dashboard_Visual_Insights.docx', b)),
  Packer.toBuffer(new Document({ styles, sections: [{ properties: land, headers: { default: mkHdr(true) }, footers: { default: ftr }, children: s6Children }] })).then(b => fs.writeFileSync('3.6_Step6_Strategy_Table.docx', b)),
]).then(() => console.log('ok'));
