// Match the geometry and type scale of the Experience / Education panels.
import {readFileSync, writeFileSync} from 'node:fs';

const assets = new URL('../assets/', import.meta.url);
const artwork = readFileSync(new URL('engineering.jpg', assets)).toString('base64');
const areas = [
  {
    title: 'AI / ML Engineering',
    focus: 'Model evaluation',
    methods: 'RLHF · Multimodal evaluation · LLM judges',
    practice: 'AI safety',
    examples: ['Red and blue teaming', 'Adversarial testing', 'Hallucination and bias assessment'],
    skills: [
      ['Data and programming', 'Python, SQL, pandas and SQLite'],
      ['Machine learning', 'PyTorch, TensorFlow, Keras, LSTM and NLP'],
    ],
  },
  {
    title: 'Agentic AI Engineering',
    focus: 'Orchestration',
    methods: 'LangGraph · LangChain · Pydantic',
    practice: 'Tool use and control',
    examples: ['Tool calling', 'Structured outputs', 'Human review of agent actions'],
    skills: [
      ['Retrieval', 'RAG, Qdrant, FAISS and FastEmbed'],
      ['APIs and observability', 'FastAPI, REST APIs and pytest', 'Portfolio work with LangSmith and Docker'],
    ],
  },
];

const sans = 'Arial,Helvetica,sans-serif';
const mono = 'ui-monospace,Consolas,monospace';
const white = '#f0f6fc';
const muted = '#c9d1d9';
function text(x, y, value, size, fill = muted, weight = 400, font = sans) {
  const label = value.replaceAll('&', '&amp;').replaceAll('<', '&lt;');
  return `<text x="${x}" y="${y}" fill="${fill}" font-family="${font}" font-size="${size}" font-weight="${weight}">${label}</text>`;
}

function panel(area, index, mobile) {
  const x = index && !mobile ? 714 : 24;
  const y = index && mobile ? 878 : 218;
  const lines = [
    `<g data-area="${area.title}" transform="translate(${x} ${y})">`,
    '<rect width="662" height="612" rx="15" fill="none" stroke="#334253" stroke-width="1.35"/>',
    '<path d="M20 0h42" stroke="#4493f8" stroke-width="2" opacity=".8"/>',
    // Each half of the artwork contains one square illustration.
    '<rect x="26" y="31" width="104" height="100" rx="12" fill="#fff"/>',
    '<g clip-path="url(#tile)">',
    `<use href="#art" x="${32 - index * 92}" y="35"/>`,
    '</g>',
    text(146, 59, area.title, 27, white, 700),
    text(146, 98, area.focus, 22, white, 600),
    text(146, 133, area.methods, 18, '#a9b8c9', 400, mono),
    text(32, 193, area.practice, 25, '#79c0ff', 700),
  ];
  area.examples.forEach((value, i) => {
    const baseline = 235 + i * 38;
    lines.push(`<circle cx="38" cy="${baseline - 7}" r="3" fill="#4493f8"/>`,
      text(54, baseline, value, 21));
  });
  lines.push('<path d="M32 350H630" stroke="#3d444d" stroke-opacity=".65"/>');
  area.skills.forEach(([label, ...details], i) => {
    const top = 396 + i * 110;
    lines.push(text(32, top, label.toUpperCase(), 18, '#91a9c3', 400, mono));
    details.forEach((value, j) => lines.push(text(32, top + 38 + j * 32, value, 22)));
  });
  return lines.concat('</g>').join('\n');
}

for (const mobile of [false, true]) {
  const width = mobile ? 700 : 1400;
  const height = mobile ? 1514 : 854;
  const svg = [
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="skills">`,
    '<title id="skills">Engineering skills</title>',
    '<defs>',
    '<pattern id="dots" width="25" height="25" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".7" fill="#3d444d" opacity=".45"/></pattern>',
    '<linearGradient id="rule"><stop stop-color="#4493f8" stop-opacity=".8"/><stop offset="1" stop-color="#4493f8" stop-opacity=".05"/></linearGradient>',
    '<clipPath id="tile"><rect x="32" y="35" width="92" height="92"/></clipPath>',
    `<image id="art" width="184" height="92" href="data:image/jpeg;base64,${artwork}"/>`,
    '</defs>',
    '<rect width="100%" height="100%" fill="#0d1117"/><rect width="100%" height="100%" fill="url(#dots)"/>',
    text(40, 49, 'TECHNICAL SKILLS', 18, '#91a9c3', 400, 'Consolas,monospace'),
    text(40, 110, 'Engineering skills', mobile ? 38 : 42, white, 700),
    text(40, 150, 'How I evaluate models and build AI agents.', 23, '#a9b8c9'),
    `<path d="M40 178H${width - 40}" stroke="url(#rule)"/>`,
    ...areas.map((area, i) => panel(area, i, mobile)),
    '</svg>',
  ];
  const filename = mobile ? 'expertise-mobile.svg' : 'expertise.svg';
  writeFileSync(new URL(filename, assets), svg.join('\n') + '\n');
}
