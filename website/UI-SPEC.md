# UI spec: GeoDE country prompts

## Audience and job

A computer vision reader, most likely the paper's authors or their students, who wants one answer in under a minute: does writing the photo's country into a CLIP prompt close the Europe to Africa gap that GeoDE measured? The second job is to let that reader open individual photos from our run and see which prompts got each one right.

## Research object and direction

GeoDE was built by paying people in each region to photograph everyday objects, so the dataset is, at heart, a collector's field log: one row per object, one tile per photo, sorted by country. The page borrows that object. It reads like a field collection sheet: a ruled sheet with object rows, region columns and a pencil-brass accent for the one mark that matters. No hero picture, no gradients.

## Type pairing

Avenir Next Condensed for headings and control labels (narrow, reads like a stamped form heading), Iowan Old Style for body text (a book face that keeps long sentences calm), Menlo for object names and prompt strings. All three ship with macOS; fallbacks are Arial Narrow, Georgia and ui-monospace. Weights 400 and 600 only.

## Palette and contrast

Light: paper #faf8f2, ink #2a2722 (14.0:1), muted #5c574d (6.8:1), Europe series slate #3f6c8f (5.3:1), Africa series clay #a33a2a (6.2:1), accent brass #8c6b00 (4.7:1, used for the selected tile outline, the primary button and focus rings).
Dark: ground #1c1b18, ink #ece8de (14.1:1), muted #b3ac9c (7.6:1), Europe #8fb6d4 (8.1:1), Africa #e58f7f (7.0:1), accent #d9b44a (8.7:1).
Every pair is listed in palette.json and checked by the QA runner.

## Spacing

4px base, steps 8, 16, 24, 32, 48. Headings 48 above, 8 below. Sheet tiles use an 8px gap.

## Layout archetype

Field collection sheet split. First screen: the question on the left, the paper's result and ours on the right as two short ledger entries, then one action ("Open the photo sheet"). Below: the measured chart, then the application, then disclosures for the paper, our extension, the reproduction, methods and limits, evidence, sources and licenses. Single column under 900px.

## Signature visualisation

The photo sheet: for one object, 36 tiles (18 Europe photos, 18 Africa photos from our cohort). Each tile is split into four horizontal bands, one per prompt (generic, with country, wrong-region country, 80 templates). A filled band means that prompt named the object correctly; a hollow band with a slash means it did not. Disagreement between prompts is visible at a glance as a tile with mixed bands. Selecting a tile opens its evidence.

## Measured chart

One paired-dot chart: for each prompt setting, Europe and Africa accuracy on our 1,440 photos as two dots joined by a line, with the paper's two values as a fifth row marked as reported, not measured by us. Values are printed beside every dot so the chart does not rely on colour.

## Control states

Buttons: idle, hover (surface step), focus (2px brass ring with offset), pressed, disabled (muted text, no ring). Tiles: idle, selected (brass outline), pinned for comparison (a small "pinned" text label). The export button is disabled until at least one photo is pinned.

## Motion

One user-started playback: "Step through the prompts" highlights each chart row in turn, four steps, then stops. Pause and reset are available. Under reduced motion the play button is hidden and all rows show at once. Playback pauses when the tab is hidden.

## Copy tone

Plain declarative sentences, numbers with their denominators, the setting named in every heading. No exclamation marks, no hype.

## References used

- GeoDE paper, Fig. 8 left (arXiv 2301.02560 v4): decided that the chart compares regions per setting, as the paper does.
- Paper field forms and specimen sheets in natural history collections: decided the ruled sheet and the per-object rows.
- Contact sheets from film photography: decided the tile grid with one mark per frame.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided no glows, no gradients, sentence-case labels and one accent.
- The /ui skill spacing and type scale: decided the 4px steps and the 1.25 type ratio.
