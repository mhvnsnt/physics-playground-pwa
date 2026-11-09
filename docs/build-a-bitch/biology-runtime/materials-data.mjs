/* Physics Playground — LAB: Biology Runtime (materials data tables).
 *
 * The data half of the BIOLOGY VARIANCE EXPANSION (research doc:
 * docs/build-a-bitch/BIOLOGICAL-MATERIALS.md). Everything the
 * materials layer knows lives here as DATA — palettes, the horizontal
 * driver table, medication colour routes — so the engine in
 * materials.mjs stays a thin deterministic combiner and every value
 * can be audited against its citation without reading code.
 *
 * LABELLING (binding, project-wide): every entry carries a
 * confidence_label — MEASURED (published measurement/scale/clinical
 * anchor), DERIVED (computed from measured anchors by a stated rule),
 * CONVENTION (a representative value for a documented phenomenon —
 * the mechanism is real, the exact number/hex is a design read),
 * LORE (popular claim with no controlled evidence — kept ONLY so it
 * can be labelled and excluded from mechanics).
 *
 * PALETTE RULE (owner order 2026-11-09): a colour enters a palette
 * only with a named real mechanism. A colour with no mechanism is
 * excluded, not invented. LORE entries carry hex: null by design.
 */

'use strict';

/* ---------- imaginative palettes, mechanism-bound ---------------- */
export const PALETTES = {
  urine: [
    { hex: '#FFFFC7', label: 'pale straw', mechanism: 'urochrome at high dilution — Armstrong level 1', confidence_label: 'MEASURED' },
    { hex: '#FFF955', label: 'yellow', mechanism: 'urochrome at typical concentration — Armstrong level 4', confidence_label: 'MEASURED' },
    { hex: '#C99F48', label: 'dark amber', mechanism: 'urochrome concentrated by water deficit — Armstrong level 7', confidence_label: 'MEASURED' },
    { hex: '#938C4A', label: 'brown-amber', mechanism: 'maximal urochrome concentration — Armstrong level 8', confidence_label: 'MEASURED' },
    { hex: '#F5F2E4', label: 'near-clear dilute', mechanism: 'arousal-emptied bladder fluid is dilute (Salama 2015)', confidence_label: 'DERIVED' },
    { hex: '#DDE82A', label: 'fluorescent neon yellow-green', mechanism: 'riboflavin (vitamin B2) surplus excreted renally', confidence_label: 'MEASURED' },
    { hex: '#CE3366', label: 'pink-red (beeturia)', mechanism: 'betacyanin not fully broken down; visible in ~10–14% of people', confidence_label: 'MEASURED' },
    { hex: '#E8762D', label: 'orange-red', mechanism: 'rifampin / phenazopyridine pigment excretion', confidence_label: 'MEASURED' },
    { hex: '#E3C93B', label: 'deep yellow', mechanism: 'curcumin (turmeric) excretion', confidence_label: 'CONVENTION' },
    { hex: '#2E6E8E', label: 'blue-green', mechanism: 'methylene blue / blue colourant mixing with yellow urochrome', confidence_label: 'MEASURED' },
    { hex: '#6C4AB0', label: 'purple (PUBS)', mechanism: 'bacterial indoxyl sulfatase/phosphatase → indigo (blue) + indirubin (red) on catheter plastic — purple urine bag syndrome', confidence_label: 'MEASURED' },
    { hex: '#6E243E', label: 'port-wine red-brown', mechanism: 'porphyrin intermediates in porphyria (input hook)', confidence_label: 'MEASURED' },
    { hex: '#7A4A16', label: 'dark tea', mechanism: 'bilirubinuria — conjugated bilirubin spill (input hook)', confidence_label: 'CONVENTION' },
    { hex: '#9E2B25', label: 'red', mechanism: 'hematuria (input hook — the engine has no injury model)', confidence_label: 'CONVENTION' }
  ],
  stool: [
    { hex: '#6B4226', label: 'mid brown', mechanism: 'stercobilin — complete bacterial reduction of bilirubin in transit', confidence_label: 'MEASURED' },
    { hex: '#7A7A2E', label: 'green-yellow', mechanism: 'biliverdin incompletely reduced — fast transit', confidence_label: 'MEASURED' },
    { hex: '#3E2723', label: 'dark brown', mechanism: 'long colonic dwell — extended reduction + water loss', confidence_label: 'DERIVED' },
    { hex: '#B3A58C', label: 'clay / acholic', mechanism: 'no bile pigment reaches the gut (biliary obstruction route)', confidence_label: 'MEASURED' },
    { hex: '#D6BC7A', label: 'pale yellow, greasy', mechanism: 'steatorrhea — unabsorbed fat (input hook)', confidence_label: 'MEASURED' },
    { hex: '#17120E', label: 'black, tarry (melena)', mechanism: 'upper-GI blood digested by acid/enzymes in transit (input hook)', confidence_label: 'MEASURED' },
    { hex: '#232323', label: 'black-green', mechanism: 'iron supplements / bismuth subsalicylate — the benign melena mimic', confidence_label: 'MEASURED' },
    { hex: '#191919', label: 'uniform black', mechanism: 'activated charcoal — black but formed, not tarry', confidence_label: 'MEASURED' },
    { hex: '#A4133C', label: 'beet red', mechanism: 'betacyanin in stool — NOT population-gated (unlike urine)', confidence_label: 'MEASURED' },
    { hex: '#3E6B2F', label: 'leaf green', mechanism: 'chlorophyll / green food colour passing through', confidence_label: 'MEASURED' },
    { hex: '#8E2323', label: 'red streaking (hematochezia)', mechanism: 'lower-GI blood, undigested (input hook)', confidence_label: 'CONVENTION' },
    { hex: '#B03030', label: 'dye red', mechanism: 'red colourant (Red 40 class) at high dose — blood mimic', confidence_label: 'MEASURED' },
    { hex: '#C77B3A', label: 'orange', mechanism: 'sustained carotene load (carrot / sweet potato)', confidence_label: 'CONVENTION' }
  ],
  vomit: [
    { hex: '#CFC493', label: 'pale gastric fluid', mechanism: 'liquid fraction of gastric contents between meals', confidence_label: 'CONVENTION' },
    { hex: '#66751F', label: 'bile green', mechanism: 'biliverdin — bile fraction takes over as the stomach empties', confidence_label: 'MEASURED' },
    { hex: '#8FA31F', label: 'bright bile yellow-green', mechanism: 'bile mixed into pale gastric fluid mid-series', confidence_label: 'DERIVED' },
    { hex: '#2E1B10', label: 'coffee-ground', mechanism: 'blood + gastric acid → acid hematin, granular (input hook)', confidence_label: 'MEASURED' },
    { hex: '#9E1B1B', label: 'bright red', mechanism: 'fresh blood — hematemesis (input hook)', confidence_label: 'MEASURED' },
    { hex: '#C23B6E', label: 'bright pink', mechanism: 'meal pigment (berry/dye) expelled before digestion — the meal-colour rule', confidence_label: 'CONVENTION' },
    { hex: '#C97A24', label: 'orange', mechanism: 'meal pigment (curry / carotene) — the meal-colour rule', confidence_label: 'CONVENTION' },
    { hex: '#5B2A6E', label: 'purple', mechanism: 'meal pigment (berry/ube drinks and dyes) — the meal-colour rule', confidence_label: 'CONVENTION' }
  ],
  sebum: [
    { hex: '#E8D9A0', label: 'pale-yellow lipid film', mechanism: 'sebum is a pale-yellow oil; the render variable is sheen + film rebuild, not hue', confidence_label: 'CONVENTION' }
  ],
  sweat: [
    { hex: '#F2F5F4', label: 'colourless', mechanism: 'eccrine/apocrine sweat is colourless; odour is bacterial, later', confidence_label: 'MEASURED' },
    { hex: '#D9B23A', label: 'yellow (chromhidrosis)', mechanism: 'apocrine lipofuscin, low oxidation — case-report rare, profile-gated', confidence_label: 'MEASURED' },
    { hex: '#8A8A3A', label: 'yellow-green (chromhidrosis)', mechanism: 'apocrine lipofuscin, mid oxidation', confidence_label: 'DERIVED' },
    { hex: '#5F7A3A', label: 'green (chromhidrosis)', mechanism: 'apocrine lipofuscin, mid-high oxidation', confidence_label: 'DERIVED' },
    { hex: '#33536E', label: 'blue (chromhidrosis)', mechanism: 'apocrine lipofuscin, high oxidation', confidence_label: 'MEASURED' },
    { hex: '#1C2733', label: 'black (chromhidrosis)', mechanism: 'apocrine lipofuscin, full oxidation', confidence_label: 'MEASURED' }
  ],
  saliva: [
    { hex: '#F4F6F5', label: 'clear, watery', mechanism: 'serous saliva at rest/stimulation baseline', confidence_label: 'CONVENTION' },
    { hex: '#E9EDE6', label: 'ropy, viscous', mechanism: 'mucous fraction dominates under sympathetic drive / dehydration', confidence_label: 'DERIVED' }
  ],
  cervical_mucus: [
    { hex: '#EFE7D2', label: 'creamy white', mechanism: 'follicular-phase mucus — low water, sticky', confidence_label: 'MEASURED' },
    { hex: '#F7F4EC', label: 'clear egg-white', mechanism: 'periovulatory oestrogen peak — ~98% water, spinnbarkeit 3–5 cm (to 8+)', confidence_label: 'MEASURED' },
    { hex: '#F2EFE6', label: 'thick white', mechanism: 'luteal progesterone-dominant mucus plug', confidence_label: 'MEASURED' },
    { hex: '#7A2E22', label: 'menstrual flow', mechanism: 'menses — blood + shed endometrium', confidence_label: 'MEASURED' }
  ],
  skene: [
    { hex: '#EFEDE6', label: 'clear-translucent', mechanism: 'Skene gland secretion — distinct from bladder-origin squirting', confidence_label: 'MEASURED' }
  ],
  semen: [
    { hex: '#ECEAE4', label: 'whitish-grey, opalescent', mechanism: 'seminal plasma baseline; gel on emission, PSA liquefaction in 15–30 min', confidence_label: 'MEASURED' },
    { hex: '#E3D9A8', label: 'faint yellow cast', mechanism: 'aged fluid after abstinence / urine admixture traces', confidence_label: 'DERIVED' },
    { hex: '#C47474', label: 'pink-red', mechanism: 'hematospermia, fresh blood (input hook)', confidence_label: 'MEASURED' },
    { hex: '#7A4A3A', label: 'rust-brown', mechanism: 'hematospermia, oxidised old blood (input hook)', confidence_label: 'MEASURED' },
    { hex: '#B9BC5E', label: 'yellow-green', mechanism: 'leukocytospermia — white-cell load from infection/inflammation (input hook)', confidence_label: 'MEASURED' },
    { hex: null, label: 'diet sweetness / colour claims', mechanism: 'popular claims (e.g. pineapple) — no controlled-trial evidence; excluded from mechanics', confidence_label: 'LORE' }
  ]
};

/* ---------- horizontal drivers: one input, many materials -------- */
export const DRIVERS = [
  {
    id: 'diet_pigments', affects: ['urine', 'stool', 'vomit', 'sweat'],
    mechanism: 'ingested pigments (betacyanin, riboflavin, anthocyanin, chlorophyll, curcumin, carotene, food dyes) are absorbed/excreted on pigment-specific clocks and tint every fluid on their route; vomit shows them first (undigested), urine/stool after their onset windows',
    confidence_label: 'MEASURED'
  },
  {
    id: 'hydration', affects: ['urine', 'saliva', 'cervical_mucus', 'stool'],
    mechanism: 'water balance concentrates urochrome (Armstrong scale), thickens saliva toward ropy, shifts mucus water fraction, and — via colonic water reabsorption — firms stool',
    confidence_label: 'MEASURED'
  },
  {
    id: 'transit_time', affects: ['stool', 'vomit'],
    mechanism: 'colonic dwell sets biliverdin→stercobilin reduction completeness (green→brown→dark) and Bristol form/water; gastric dwell sets vomit solid fraction and bile takeover across an expulsion series',
    confidence_label: 'MEASURED'
  },
  {
    id: 'cycle_hormones', affects: ['cervical_mucus', 'skene', 'sebum'],
    mechanism: 'oestrogen peak → watery stretchy mucus; progesterone → thick plug; sebum follows slow endocrine level only — there is NO acute sebum route (established honesty rule)',
    confidence_label: 'MEASURED'
  },
  {
    id: 'medications', affects: ['urine', 'stool'],
    mechanism: 'drug pigments and drug-adjacent compounds excrete in urine/stool with characteristic colours (see MED_ROUTES); senna-class anthraquinones also shorten transit (looser Bristol)',
    confidence_label: 'MEASURED'
  },
  {
    id: 'illness_hooks', affects: ['urine', 'stool', 'vomit', 'semen'],
    mechanism: 'pathology routes are INPUT HOOKS, default off — the engine has no injury/disease model: GI bleeding (melena / hematochezia / coffee-ground), biliary obstruction (acholic stool + bilirubinuria together), fat malabsorption (steatorrhea), infection (leukocytospermia, chromhidrosis-class bacteria), PUBS bacteriuria',
    confidence_label: 'MEASURED'
  },
  {
    id: 'exertion', affects: ['sweat'],
    mechanism: 'exertion and heat drive sweat RATE and latency (body-state exertion axis); sweat colour does not change with exertion — colour needs a pigment/chromhidrosis route',
    confidence_label: 'MEASURED'
  },
  {
    id: 'time_ageing', affects: ['vomit', 'semen', 'stool'],
    mechanism: 'materials change after formation: vomit bile fraction rises across an expulsion series; blood oxidises fresh-red → rust-brown in semen/stool; semen yellows with abstinence ageing',
    confidence_label: 'MEASURED'
  }
];

/* ---------- medication / compound colour routes ------------------ */
/* id → per-target hex + note. Values are representative anchors for
 * documented drug-colour effects (clinical urinalysis/stool tables). */
export const MED_ROUTES = {
  rifampin: { urine: '#E8762D', note: 'rifampin: orange-red urine (and other body fluids)' },
  phenazopyridine: { urine: '#E8762D', note: 'phenazopyridine: orange urine' },
  methylene_blue: { urine: '#2E6E8E', stool: '#2F5D50', note: 'methylene blue: blue-green urine (blue pigment + yellow urochrome), green stool' },
  nitrofurantoin: { urine: '#5A4020', note: 'nitrofurantoin: brown urine' },
  propofol: { urine: '#4E7A4E', note: 'propofol: green urine (phenol metabolites)' },
  hydroxocobalamin: { urine: '#B03A2E', note: 'hydroxocobalamin: red urine' },
  iron: { stool: '#232323', note: 'iron: black-green stool, formed — benign melena mimic' },
  bismuth: { stool: '#232323', note: 'bismuth subsalicylate: black-green stool — benign melena mimic' },
  charcoal: { stool: '#191919', note: 'activated charcoal: uniform black stool, not tarry' },
  barium: { stool: '#CFC8B8', note: 'barium contrast: pale chalky stool — acholic mimic' }
};

/* ---------- consistency / render-parameter conventions ----------- */
/* Bristol water fractions are DERIVED (Lewis & Heaton 1997 form ↔
 * water/transit relation, via fluid-appearance.mjs). The numeric
 * viscosity/chunkiness/opacity mappings in materials.mjs are
 * CONVENTION render parameters hung on those measured classes. */
export const CONSISTENCY_NOTES = {
  stool_water_basis: 'DERIVED from Bristol form ↔ water content/transit relation (Lewis & Heaton 1997)',
  render_mapping: 'CONVENTION — viscosity/chunkiness/opacity numbers are renderer parameters derived from the measured classes, not physiological measurements'
};

export default { PALETTES, DRIVERS, MED_ROUTES, CONSISTENCY_NOTES };
