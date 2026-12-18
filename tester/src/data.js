/* Data for the Hashmi Nastaleeq tester. */

export const SAMPLES = [
  {
    id: 'bismillah',
    label: 'بسم اللہ',
    text: 'بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ',
  },
  {
    id: 'hamd',
    label: 'حمد',
    text: 'الحمد للہ رب العالمین، الرحمن الرحیم، مالک یوم الدین',
  },
  {
    id: 'paragraph',
    label: 'پیراگراف',
    text:
      'اردو دنیا کی سب سے خوبصورت زبانوں میں سے ایک ہے۔ اس کی خوبصورتی کا ایک بڑا حصہ نستعلیق خطاطی ہے، ' +
      'جو کاغذ پر سیاہی کی لہروں کی طرح بہتی ہے۔ جب قلم کاغذ پر رکھا جاتا ہے تو حروف ایک دوسرے میں اس طرح ' +
      'پرو جاتے ہیں کہ الفاظ ایک مسلسل بہاؤ بن جاتے ہیں۔',
  },
  {
    id: 'sher',
    label: 'شعر',
    text:
      'ستاروں سے آگے جہاں اور بھی ہیں\n' +
      'ابھی عشق کے امتحاں اور بھی ہیں',
  },
  {
    id: 'ghalib',
    label: 'غالب',
    text:
      'ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے\n' +
      'بہت نکلے مرے ارمان لیکن پھر بھی کم نکلے',
  },
  {
    id: 'alphabet',
    label: 'حروفِ تہجی',
    text: 'ا ب پ ت ٹ ث ج چ ح خ د ڈ ذ ر ڑ ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ہ ھ ء ی ے',
  },
  {
    id: 'numbers',
    label: 'اعداد',
    text: '۱۲۳۴۵۶۷۸۹۰ — 0123456789 — ۱۹۴۷ء میں آزادی ملی',
  },
  {
    id: 'punctuation',
    label: 'علامات',
    text: '! ، ۔ ؟ ؛ : « » ( ) [ ] ۔۔۔ ٭ ؎',
  },
]

/* Urdu letters with Roman names, for the contextual-forms inspector. */
export const LETTERS = [
  ['ا', 'alif', false],
  ['ب', 'be', true],
  ['پ', 'pe', true],
  ['ت', 'te', true],
  ['ٹ', 'tte', true],
  ['ث', 'se', true],
  ['ج', 'jeem', true],
  ['چ', 'che', true],
  ['ح', 'bari he', true],
  ['خ', 'khe', true],
  ['د', 'daal', false],
  ['ڈ', 'ddaal', false],
  ['ذ', 'zaal', false],
  ['ر', 're', false],
  ['ڑ', 'rre', false],
  ['ز', 'ze', false],
  ['ژ', 'zhe', false],
  ['س', 'seen', true],
  ['ش', 'sheen', true],
  ['ص', 'swaad', true],
  ['ض', 'zwaad', true],
  ['ط', 'toe', true],
  ['ظ', 'zoe', true],
  ['ع', 'ain', true],
  ['غ', 'ghain', true],
  ['ف', 'fe', true],
  ['ق', 'qaaf', true],
  ['ک', 'kaaf', true],
  ['گ', 'gaaf', true],
  ['ل', 'laam', true],
  ['م', 'meem', true],
  ['ن', 'noon', true],
  ['ں', 'noon ghunna', true],
  ['و', 'wow', false],
  ['ہ', 'choti he', true],
  ['ھ', 'do chashmi he', true],
  ['ء', 'hamza', false],
  ['ی', 'choti ye', true],
  ['ے', 'bari ye', false],
  ['آ', 'alif madda', false],
  ['ؤ', 'wow hamza', false],
  ['ئ', 'ye hamza', true],
  ['ۃ', 'te marbuta', false],
]

/* Characters covered by the font, shown in the glyph map. */
export const GLYPH_MAP_RANGES = [
  { label: 'Urdu / Arabic', from: 0x0600, to: 0x06ff },
  { label: 'Arabic Presentation', from: 0xfd3e, to: 0xfdff },
  { label: 'Latin & digits', from: 0x0020, to: 0x00ff },
]

/* A rough, curated list of the code points the font actually maps. */
export const MAPPED = (() => {
  const out = []
  const push = (cp) => out.push(cp)
  // Latin / punctuation
  for (let cp = 0x20; cp <= 0x7e; cp++) push(cp)
  push(0xa0, 0xa1, 0xa2, 0xa3, 0xa4, 0xa5, 0xa6, 0xa7, 0xa9, 0xaa, 0xab,
    0xac, 0xad, 0xae, 0xaf, 0xb0, 0xb1, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6,
    0xb7, 0xb8, 0xb9, 0xba, 0xbb, 0xbc, 0xbd, 0xbe, 0xbf)
  for (let cp = 0xc0; cp <= 0xff; cp++) push(cp)
  push(0x153, 0x160, 0x161, 0x178, 0x17d, 0x17e, 0x2dc, 0x37e)
  // Arabic block
  const arabic = [
    0x600, 0x601, 0x602, 0x603, 0x60c, 0x60e, 0x60f, 0x610, 0x611, 0x612,
    0x613, 0x614, 0x61b, 0x61f, 0x621, 0x622, 0x623, 0x624, 0x625, 0x626,
    0x627, 0x628, 0x629, 0x62a, 0x62b, 0x62c, 0x62d, 0x62e, 0x62f, 0x630,
    0x631, 0x632, 0x633, 0x634, 0x635, 0x636, 0x637, 0x638, 0x639, 0x63a,
    0x641, 0x642, 0x643, 0x644, 0x645, 0x646, 0x647, 0x648, 0x649, 0x64a,
    0x64b, 0x64c, 0x64d, 0x64e, 0x64f, 0x650, 0x651, 0x652, 0x653, 0x654,
    0x655, 0x656, 0x657, 0x66a, 0x66b, 0x66c, 0x66d, 0x670, 0x674, 0x679,
    0x67a, 0x67b, 0x67c, 0x67d, 0x67e, 0x67f, 0x680, 0x681, 0x683, 0x684,
    0x685, 0x686, 0x687, 0x688, 0x689, 0x68a, 0x68c, 0x68d, 0x68f, 0x691,
    0x693, 0x696, 0x698, 0x699, 0x69a, 0x6a6, 0x6a9, 0x6aa, 0x6ab, 0x6af,
    0x6b1, 0x6b3, 0x6ba, 0x6bb, 0x6bc, 0x6be, 0x6c1, 0x6c2, 0x6c3, 0x6cc,
    0x6cd, 0x6d0, 0x6d2, 0x6d4, 0x6e4,
  ]
  arabic.forEach(push)
  for (let cp = 0x6f0; cp <= 0x6f9; cp++) push(cp)
  push(0x6fd, 0x6fe, 0x2006, 0x200c, 0x200d, 0x200e, 0x200f)
  push(0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d, 0x2022, 0x2024,
    0x2026, 0x203a, 0x20ac, 0x2122, 0x2219)
  push(0xfd3e, 0xfd3f, 0xfdf2, 0xfdfa)
  return out
})()

export const hex = (cp) => 'U+' + cp.toString(16).toUpperCase().padStart(4, '0')
export const ch = (cp) => String.fromCodePoint(cp)
