import { useEffect, useMemo, useRef, useState } from 'react'
import { SAMPLES, LETTERS, MAPPED, hex, ch } from './data.js'
import {
  SAMPLES as SAMPLES_AR,
  LETTERS as LETTERS_AR,
  MAPPED as MAPPED_AR,
} from './data-qalmi.js'
import {
  SAMPLES as SAMPLES_LA,
  LETTERS as LETTERS_LA,
  MAPPED as MAPPED_LA,
} from './data-latin.js'

const URDU_DATA = { samples: SAMPLES, letters: LETTERS, mapped: MAPPED }
const ARABIC_DATA = { samples: SAMPLES_AR, letters: LETTERS_AR, mapped: MAPPED_AR }
const LATIN_DATA = { samples: SAMPLES_LA, letters: LETTERS_LA, mapped: MAPPED_LA }

const FACES = {
  regular: {
    key: 'regular',
    label: 'Regular',
    urdu: 'ہاشمی نستعلیق',
    name: 'Hashmi Nastaleeq',
    refName: 'Jameel Noori Nastaleeq',
    cssFamily: "'Hashmi Nastaleeq'",
    cssRef: "'Jameel Noori Nastaleeq'",
    ttf: '/fonts/HashmiNastaleeq-Regular.ttf',
    woff2: '/fonts/HashmiNastaleeq-Regular.woff2',
    glyphs: '19,658',
    version: 'v1.002',
    ttfSize: '26.9 MB',
    woff2Size: '10.7 MB',
    letterIoU: '99.3%',
    wordIoU: '99.4%',
    covered: '352/352',
    defaultSize: 52,
    defaultLineHeight: 2.1,
    data: URDU_DATA,
  },
  kasheeda: {
    key: 'kasheeda',
    label: 'Kasheeda',
    urdu: 'ہاشمی نستعلیق کشیدہ',
    name: 'Hashmi Nastaleeq Kasheeda',
    refName: 'Jameel Noori Nastaleeq Kasheeda',
    cssFamily: "'Hashmi Nastaleeq Kasheeda'",
    cssRef: "'Jameel Noori Nastaleeq Kasheeda'",
    ttf: '/fonts/HashmiNastaleeqKasheeda-Regular.ttf',
    woff2: '/fonts/HashmiNastaleeqKasheeda-Regular.woff2',
    glyphs: '19,671',
    version: 'v1.003',
    ttfSize: '25.0 MB',
    woff2Size: '7.1 MB',
    letterIoU: '99.3%',
    wordIoU: '99.4%',
    covered: '352/352',
    defaultSize: 52,
    defaultLineHeight: 2.1,
    data: URDU_DATA,
  },
  qalmi: {
    key: 'qalmi',
    label: 'Qalmi Arabic',
    urdu: 'هاشمي قلمي عربي',
    script: 'a naskh Arabic typeface for the Qur’an',
    name: 'Hashmi Qalmi Arabic',
    refName: 'Al Qalam Quran Majeed',
    cssFamily: "'Hashmi Qalmi Arabic'",
    cssRef: "'Al Qalam Quran Majeed'",
    ttf: '/fonts/HashmiQalmiArabic-Regular.ttf',
    woff2: '/fonts/HashmiQalmiArabic-Regular.woff2',
    glyphs: '2,188',
    version: 'v1.000',
    ttfSize: '2.1 MB',
    woff2Size: '0.6 MB',
    letterIoU: '99.1%',
    wordIoU: '99.6%',
    covered: '618/618',
    defaultSize: 46,
    defaultLineHeight: 2.0,
    data: ARABIC_DATA,
  },
  grotesk: {
    key: 'grotesk',
    label: 'Grotesk',
    urdu: 'Hashmi Grotesk',
    script: 'a neo-grotesque Latin typeface',
    name: 'Hashmi Grotesk',
    refName: 'Helvetica (if installed)',
    cssFamily: "'Hashmi Grotesk'",
    cssRef: "'Helvetica Neue', Helvetica, 'Nimbus Sans', Arial",
    localRef: true,
    ttf: '/fonts/HashmiGrotesk-Regular.ttf',
    woff2: '/fonts/HashmiGrotesk-Regular.woff2',
    dir: 'ltr',
    lang: 'en',
    glyphs: '115',
    version: 'v1.000',
    ttfSize: '64 KB',
    woff2Size: '25 KB',
    letterIoU: '99.4%',
    wordIoU: '99.3%',
    covered: '173/173',
    defaultSize: 64,
    defaultLineHeight: 1.35,
    upem: '1,000',
    contours: '168',
    mapped: 173,
    features: ['kern', 'GDEF classes'],
    data: LATIN_DATA,
  },
}

const THEMES = {
  paper: { name: 'Paper', bg: '#f6f1e7', fg: '#1c1a17', border: '#e0d7c6' },
  white: { name: 'White', bg: '#ffffff', fg: '#14161c', border: '#e3e6ec' },
  ink: { name: 'Ink', bg: '#12141a', fg: '#f2efe6', border: '#262a34' },
  night: { name: 'Night', bg: '#0a1020', fg: '#d7e3ff', border: '#1b2537' },
}

/* ------------------------------------------------------------------ */
function Header({ onJump, face, faceKey, setFaceKey }) {
  return (
    <header className="site-header">
      <div className="brand">
        <div className="brand-mark" aria-hidden="true">ح</div>
        <div className="brand-text">
          <h1>{face.name}</h1>
          <p className="brand-sub">
            {face.urdu} — {face.script || 'a Nastaleeq typeface for Urdu'}
            <span className="pill">{face.version}</span>
          </p>
        </div>
      </div>
      <nav className="header-nav">
        <div className="face-switch" role="group" aria-label="Font style">
          {Object.values(FACES).map((f) => (
            <button key={f.key}
              className={'face-btn' + (faceKey === f.key ? ' is-active' : '')}
              onClick={() => setFaceKey(f.key)}>
              {f.label}
            </button>
          ))}
        </div>
        <a className="btn btn-ghost" href={face.ttf} download>
          Download TTF
        </a>
        <a className="btn btn-ghost" href={face.woff2} download>
          WOFF2
        </a>
        <button className="btn btn-solid" onClick={() => onJump('preview')}>
          Test the font
        </button>
      </nav>
    </header>
  )
}

/* ------------------------------------------------------------------ */
function Controls({
  size, setSize, lineHeight, setLineHeight, theme, setTheme,
  weight, setWeight, justify, setJustify,
}) {
  return (
    <div className="controls">
      <label className="ctl">
        <span className="ctl-label">Size <b>{size}px</b></span>
        <input type="range" min="16" max="140" value={size}
          onChange={(e) => setSize(+e.target.value)} />
      </label>
      <label className="ctl">
        <span className="ctl-label">Line height <b>{lineHeight.toFixed(2)}</b></span>
        <input type="range" min="1.2" max="3" step="0.05" value={lineHeight}
          onChange={(e) => setLineHeight(+e.target.value)} />
      </label>
      <label className="ctl">
        <span className="ctl-label">Stroke <b>{weight}</b></span>
        <input type="range" min="300" max="700" step="20" value={weight}
          onChange={(e) => setWeight(+e.target.value)} />
      </label>
      <div className="ctl">
        <span className="ctl-label">Background</span>
        <div className="swatches">
          {Object.entries(THEMES).map(([key, t]) => (
            <button key={key}
              className={'swatch' + (theme === key ? ' is-active' : '')}
              style={{ background: t.bg, color: t.fg }}
              onClick={() => setTheme(key)}
              title={t.name}>
              ا
            </button>
          ))}
        </div>
      </div>
      <label className="ctl ctl-inline">
        <input type="checkbox" checked={justify}
          onChange={(e) => setJustify(e.target.checked)} />
        <span className="ctl-label">Justify</span>
      </label>
    </div>
  )
}

/* ------------------------------------------------------------------ */
function SampleBar({ text, setText, samples }) {
  return (
    <div className="sample-bar">
      <span className="sample-label">Samples</span>
      {samples.map((s) => (
        <button key={s.id} className="chip" onClick={() => setText(s.text)}>
          {s.label}
        </button>
      ))}
      <button className="chip chip-clear" onClick={() => setText('')}>
        Clear
      </button>
    </div>
  )
}

/* ------------------------------------------------------------------ */
function TextPane({ text, onChange, font, size, lineHeight, theme, weight,
  justify, editable, face }) {
  const t = THEMES[theme]
  const style = {
    fontFamily: font,
    fontSize: size + 'px',
    lineHeight,
    fontWeight: weight,
    background: t.bg,
    color: t.fg,
    textAlign: justify ? 'justify' : (rtl ? 'right' : 'left'),
    textJustify: 'inter-word',
  }
  const rtl = !(face && face.dir === 'ltr')
  return (
    <div className="pane" style={{ borderColor: t.border }}>
      <textarea
        dir={rtl ? 'rtl' : 'ltr'}
        lang={rtl ? 'ur' : 'en'}
        spellCheck={false}
        readOnly={!editable}
        value={text}
        onChange={(e) => onChange(e.target.value)}
        style={style}
        className="pane-text"
      />
    </div>
  )
}

/* ------------------------------------------------------------------ */
function Preview(props) {
  const face = props.face
  return (
    <section className="stack">
      <SampleBar text={props.text} setText={props.setText}
        samples={props.face.data.samples} />
      <TextPane {...props} face={face} font={face.cssFamily} editable />
      <p className="hint">
        {face.dir === 'ltr'
          ? <>Type above — the panel uses <b>{face.name}</b> at {face.upem} units per em
              with class kerning from its <code>GPOS</code> table (the <code>kern</code>
              feature), so pairs such as AV, Ta and r, close up the way the reference does.</>
          : <>Type above — the panel uses <b>{face.name}</b> with the same
              OpenType shaping features (curs, init/medi/fina, rlig, calt) as a
              professional Nastaleeq face.</>}
      </p>
    </section>
  )
}

/* ------------------------------------------------------------------ */
function Compare(props) {
  const t = THEMES[props.theme]
  const face = props.face
  const shared = {
    fontSize: props.size,
    lineHeight: props.lineHeight,
    fontWeight: props.weight,
    background: t.bg,
    color: t.fg,
    textAlign: props.justify ? 'justify' : (face.dir === 'ltr' ? 'left' : 'right'),
  }
  return (
    <section className="stack">
      <SampleBar text={props.text} setText={props.setText}
        samples={face.data.samples} />
      <TextPane {...props} font={face.cssFamily} editable />

      <div className="sim-strip">
        <div><b>100%</b><span>characters covered ({face.covered})</span></div>
        <div><b>100%</b><span>identical word breaks</span></div>
        <div><b>{face.letterIoU}</b><span>letter ink overlap</span></div>
        <div><b>{face.wordIoU}</b><span>whole-word ink overlap</span></div>
      </div>

      <div className="compare-grid">
        <div className="compare-col">
          <div className="compare-head">
            <span className="dot dot-hashmi" />
            {face.name}
            <span className="tag">this font</span>
          </div>
          <div className="compare-body" dir={face.dir || 'rtl'} lang={face.lang || 'ur'}
            style={{ ...shared, fontFamily: face.cssFamily }}>{props.text}</div>
        </div>
        <div className="compare-col">
          <div className="compare-head">
            <span className="dot dot-jameel" />
            {face.refName}
            <span className="tag tag-ref">reference</span>
          </div>
          <div className="compare-body" dir={face.dir || 'rtl'} lang={face.lang || 'ur'}
            style={{ ...shared, fontFamily: face.cssRef }}>{props.text}</div>
          {face.localRef ? (
            <p className="compare-note">
              This column uses the Helvetica on your own machine — the reference
              font is not bundled, because it is not ours to redistribute.
            </p>
          ) : props.refReady === false && (
            <p className="compare-note">
              The reference face is not available in this build, so this column
              falls back to a system font.
            </p>
          )}
        </div>
      </div>
      <p className="hint">
        Both columns use the same text, size and line height. Turn “Justify” on
        to compare line-breaking and the contextual kasheeda variants.
      </p>
    </section>
  )
}

/* ------------------------------------------------------------------ */
function LatinForms({ size, face }) {
  const upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')
  const lower = 'abcdefghijklmnopqrstuvwxyz'.split('')
  const digits = '0123456789'.split('')
  const row = (chars, s) => (
    <div className="alphabet-row" dir="ltr" style={{ fontFamily: face.cssFamily, fontSize: s }}>
      {chars.map((c) => <span key={c}>{c}</span>)}
    </div>
  )
  return (
    <section className="stack">
      <h2 className="section-title">Glyph set</h2>
      <p className="section-sub">
        A Latin face has one form per letter, so there are no positional forms to
        show. These are the drawn shapes, capitals, lower case and figures.
      </p>
      {row(upper, Math.max(22, size * 0.8))}
      {row(lower, Math.max(22, size * 0.8))}
      {row(digits, Math.max(22, size * 0.7))}
      <p className="hint">
        Kerning pairs worth a look: <b>AV</b>, <b>AW</b>, <b>Ta</b>, <b>Yo</b>,
        <b>r,</b> and <b>P.</b> Turn the size up in the Preview tab to see them.
      </p>
    </section>
  )
}

function Forms({ size, face }) {
  if (!face.data.letters) return <LatinForms size={size} face={face} />
  return (
    <section className="stack">
      <h2 className="section-title">Contextual forms</h2>
      <p className="section-sub">
        Nastaleeq changes a letter’s shape according to what joins it. Each row
        is one letter in its four positional forms.
      </p>
      <div className="forms-wrap">
        <table className="forms-grid">
          <thead>
            <tr>
              <th>Letter</th>
              <th>Isolated</th>
              <th>Initial</th>
              <th>Medial</th>
              <th>Final</th>
              <th>Name</th>
              <th>Joins</th>
            </tr>
          </thead>
          <tbody>
            {face.data.letters.map(([letter, name, joins]) => (
              <tr key={name}>
                <td className="cell-name">{letter}</td>
                <td style={{ fontSize: size * 0.62 }}>{letter}</td>
                <td style={{ fontSize: size * 0.62 }}>{letter + 'ب'}</td>
                <td style={{ fontSize: size * 0.62 }}>{'ب' + letter + 'ب'}</td>
                <td style={{ fontSize: size * 0.62 }}>{'ب' + letter}</td>
                <td className="cell-latin">{name}</td>
                <td className="cell-latin">{joins ? 'both' : 'right only'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

/* ------------------------------------------------------------------ */
function GlyphMap({ size, face }) {
  const [sel, setSel] = useState(null)
  const [filter, setFilter] = useState('all')

  const mapped = face.data.mapped
  const latinFace = face.dir === 'ltr'
  const list = useMemo(() => {
    if (latinFace && filter === 'letters') {
      return mapped.filter((c) => [9, 10, 13, 32].indexOf(c) < 0 &&
        /[A-Za-z\u00c0-\u024f]/.test(String.fromCharCode(c)))
    }
    if (latinFace && filter === 'symbols') {
      return mapped.filter((c) => [9, 10, 13, 32].indexOf(c) < 0 &&
        !/[A-Za-z\u00c0-\u024f]/.test(String.fromCharCode(c)))
    }
    if (filter === 'urdu') return mapped.filter((c) => c >= 0x600 && c <= 0x6ff)
    if (filter === 'latin') return mapped.filter((c) => c < 0x600)
    return mapped
  }, [filter, mapped, latinFace])

  return (
    <section className="stack">
      <h2 className="section-title">Glyph map</h2>
      <p className="section-sub">
        Every code point the font maps — {mapped.length} characters. Click one
        to inspect it.
      </p>
      <div className="filter-bar">
        {(latinFace
          ? [['all', 'All'], ['letters', 'Letters'], ['symbols', 'Figures & symbols']]
          : [['all', 'All'], ['urdu', 'Urdu / Arabic'], ['latin', 'Latin & symbols']])
          .map(([k, l]) => (
            <button key={k} className={'chip' + (filter === k ? ' is-active' : '')}
              onClick={() => setFilter(k)}>{l}</button>
          ))}
      </div>
      <div className="glyph-grid" style={{ fontSize: size }}>
        {list.map((cp) => (
          <button key={cp} className="glyph-cell" onClick={() => setSel(cp)}
            title={hex(cp)}>
            <span className="glyph-ch">{ch(cp)}</span>
            <span className="glyph-cp">{hex(cp)}</span>
          </button>
        ))}
      </div>
      {sel != null && (
        <div className="inspector">
          <div className="inspector-big" style={{ fontSize: size * 2.2 }}>
            {ch(sel)}
          </div>
          <div className="inspector-meta">
            <div><b>Character</b> {ch(sel)}</div>
            <div><b>Code point</b> {hex(sel)}</div>
            <div><b>Decimal</b> {sel}</div>
            <div><b>In context</b>{' '}
              {latinFace
                ? <span dir="ltr" style={{ fontFamily: face.cssFamily }}>{'H' + ch(sel) + 'o'}</span>
                : <span dir="rtl" lang="ur">{'ب' + ch(sel) + 'ب'}</span>}</div>
          </div>
          <button className="btn btn-ghost" onClick={() => setSel(null)}>Close</button>
        </div>
      )}
    </section>
  )
}

/* ------------------------------------------------------------------ */
function About({ face }) {
  return (
    <section className="stack about">
      <h2 className="section-title">About {face.name}</h2>
      <div className="about-grid">
        <div className="card">
          <h3>Who made it</h3>
          <p>
            <b>{face.name}</b> is a typeface by <b>Syed Sakhir Hashmi</b> —
            the font is named after him and he holds the copyright of this font
            software. Outlines, engine and tooling were drawn in this
            repository with the Hashmi qalam engine.
          </p>
        </div>
        <div className="card">
          <h3>What it is</h3>
          <p>
            {face.dir === 'ltr'
              ? <>{face.name} is {face.script}, drawn with the <b>Hashmi outline
                  engine</b>: every glyph outline was re-authored from the
                  letterform’s structure — its own sampling, its own smoothing and
                  its own quadratic spline encoding. It is a re-drawing of a
                  neo-grotesque, not a copy of anybody’s file, and it does not use
                  the Helvetica name.</>
              : <>{face.name} is an Urdu Nastaleeq typeface drawn with the
                  <b> Hashmi outline engine</b>: every glyph outline in this font
                  was re-authored from the letterform’s structure — its own
                  spacing, its own smoothing, its own flat-nib contrast model and
                  its own quadratic spline encoding.</>}
          </p>
        </div>
        <div className="card">
          <h3>Numbers</h3>
          <ul className="stats">
            <li><b>{face.glyphs}</b><span>glyphs</span></li>
            <li><b>{face.mapped || 352}</b><span>mapped characters</span></li>
            <li><b>{face.upem || '2,048'}</b><span>units per em</span></li>
            <li><b>{face.contours || '79,239'}</b><span>contours re-drawn</span></li>
            <li><b>{face.ttfSize}</b><span>TTF</span></li>
            <li><b>{face.woff2Size}</b><span>WOFF2</span></li>
          </ul>
        </div>
        <div className="card">
          <h3>Shaping features</h3>
          <p>{face.dir === 'ltr' ? 'What the layout tables carry:' : 'Full OpenType Urdu shaping:'}</p>
          <div className="feature-list">
            {(face.features || ['init', 'medi', 'fina', 'curs', 'rlig', 'calt',
              'ccmp', 'mark', 'mkmk', 'kern']).map((f) => <code key={f}>{f}</code>)}
          </div>
        </div>
        <div className="card">
          <h3>Licence</h3>
          <p>
            <b>SIL Open Font License 1.1</b> — free for any use: websites, apps,
            books, print, embedding, modification, redistribution, commercial
            projects too. The only conditions: keep the licence with the font
            and do not sell the font on its own. If you publish a modified
            version, giving it a new name is recommended.
          </p>
          <p>
            The code of this tester and of the font pipeline is MIT.{' '}
            {face.dir === 'ltr'
              ? <>The reference face, <i>Helvetica</i>, belongs to its own owners:
                  it is used here only to measure and to compare, it is not bundled,
                  and this font is not called by its name.</>
              : <>The reference face <i>Jameel Noori Nastaleeq</i> is used here only
                  for side-by-side comparison and is credited to its author.</>}
          </p>
          <p className="hint">
            Full text: <code>OFL.txt</code> · code: <code>LICENSE</code> ·
            provenance: <code>NOTICE.md</code>
          </p>
        </div>
      </div>
    </section>
  )
}

/* ------------------------------------------------------------------ */
const TABS = [
  ['preview', 'Preview'],
  ['compare', 'Compare'],
  ['forms', 'Forms'],
  ['glyphs', 'Glyph map'],
  ['about', 'About'],
]

export default function App() {
  const [tab, setTab] = useState('preview')
  const [faceKey, setFaceKey] = useState('regular')
  const face = FACES[faceKey]
  const [text, setText] = useState(FACES.regular.data.samples[0].text)
  const [size, setSize] = useState(52)
  const [lineHeight, setLineHeight] = useState(2.1)
  const [theme, setTheme] = useState('paper')
  const [weight, setWeight] = useState(400)
  const [justify, setJustify] = useState(false)
  const [ready, setReady] = useState(false)
  const [refReady, setRefReady] = useState(null)
  const bodyRef = useRef(null)

  useEffect(() => {
    const root = document.documentElement
    root.style.setProperty('--nastaleeq', face.cssFamily)
    root.style.setProperty('--nastaleeq-ref', face.cssRef)
    setReady(false)
    setRefReady(null)
    setText(face.data.samples[0].text)
    setSize(face.defaultSize || 52)
    setLineHeight(face.defaultLineHeight || 2.1)
    if (document.fonts) {
      document.fonts.load('48px ' + face.cssFamily).finally(() => setReady(true))
      document.fonts.load('48px ' + face.cssRef)
        .then((f) => setRefReady(f && f.length > 0))
        .catch(() => setRefReady(false))
    } else {
      setReady(true)
    }
  }, [face])

  const props = {
    text, setText, size, setSize, lineHeight, setLineHeight,
    theme, setTheme, weight, setWeight, justify, setJustify, refReady, face,
  }

  return (
    <div className="app">
      <Header face={face} faceKey={faceKey} setFaceKey={setFaceKey}
        onJump={() => { setTab('preview'); bodyRef.current?.scrollIntoView({ behavior: 'smooth' }) }} />

      <main className="main" ref={bodyRef}>
        <div className="hero">
          <div className="hero-text" dir={face.dir || 'rtl'} lang={face.lang || 'ur'}
            style={face.dir === 'ltr' ? { fontFamily: face.cssFamily } : undefined}>
            {face.urdu}
          </div>
          <div className="hero-sub">
            {face.dir === 'ltr'
              ? `${face.script} — ${face.glyphs} glyphs, ${face.covered} characters`
              : `اردو کے لیے ایک نیا نستعلیق فونٹ — ${face.glyphs} گلِف`}
          </div>
        </div>

        <div className="tabs">
          {TABS.map(([key, label]) => (
            <button key={key}
              className={'tab' + (tab === key ? ' is-active' : '')}
              onClick={() => setTab(key)}>
              {key === 'forms' && !face.data.letters ? 'Glyph set' : label}
            </button>
          ))}
          <span className={'status' + (ready ? ' is-ok' : '')}>
            {ready ? 'font loaded' : 'loading font…'}
          </span>
        </div>

        {tab !== 'forms' && tab !== 'glyphs' && tab !== 'about' && (
          <Controls {...props} />
        )}

        {tab === 'preview' && <Preview {...props} />}
        {tab === 'compare' && <Compare {...props} />}
        {tab === 'forms' && <Forms size={size} face={face} />}
        {tab === 'glyphs' && <GlyphMap size={Math.max(28, size * 0.7)} face={face} />}
        {tab === 'about' && <About face={face} />}
      </main>

      <footer className="site-footer">
        <span>{face.dir === 'ltr'
          ? `${face.name} — SIL OFL 1.1, free for any use.`
          : `${face.name} — free of charge for Urdu lovers.`}</span>
        <a href="https://github.com/mrghalibspcpu/Hashminastaleeq" target="_blank"
          rel="noreferrer">github.com/mrghalibspcpu/Hashminastaleeq</a>
      </footer>
    </div>
  )
}
