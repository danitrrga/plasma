<!-- referent: none, own text: no source has a project design document -->
# Design

The design system is code: `apps/webpage/src/design-system/system.css` (the values and the look of every shared part) and
`apps/webpage/src/components/`; `pnpm dev` shows every part at `/library`. Apex's site takes this folder as a package at one
commit and adds its own colours in `apps/webpage/src/styles/apex.css` of its repository (a blue-steel "titanium" palette with
heat colours). Where this page and the code differ, the code is right. What the product is for is in
[`identity.md`](identity.md); the decisions (D numbers) are in [phase 06](../milestones/v2/phases/06-identity/context.md) and its
[boards](../milestones/v2/phases/06-identity/README.md), the earlier ones in
[phase 22](../milestones/v2/phases/22-brand-identity/README.md).

## Names and logos
- **Plasma** is the product, **Apex** its workflow (D74). Plasma is the power; Apex is the rules that hold it (D78).
- Plasma's mark is a ribbon of light in fine dust that turns and never ends. Apex's mark is two walls of light whose ends go to
  dust, the left one an exact mirror of the right (D72, D77). The name stands beside the mark in Geist.
- The two logos are final: no variants and no redrawing for small sizes. The masters are SVG (D76):
  [`plasma.svg`](../milestones/v2/phases/06-identity/board/logo/plasma.svg) and
  [`apex.svg`](../milestones/v2/phases/06-identity/board/logo/apex.svg). The copies the site uses are the small logo, the icons
  and the share picture in `apps/webpage/public/`, and Apex's in the `apex/` folder beside them in its repository.

## Look
Shared by both, except the colours, which are Plasma's.

- **Colour** (D63, D85, D92): the page is near-black, white and grey, with no accent colour. One blue, `#1c4eff`, belongs to the
  plasma and to what happens inside the scene. Green, amber and red only say done, needs you and failed.

  | | Value |
  |---|---|
  | ground | `#0a0b0b` |
  | raised, three steps | `#101111`, `#161717`, `#1f2020` |
  | text, second, quiet | `#f5f6f6`, `#a5a9ab`, `#7d8184` |
  | done, needs you, failed | `#8fd19e`, `#e8c268`, `#f0655a` |

- **Type**: Geist for words, Geist Mono for commands and labels.
- **Shape** (D48): the page is square; the app panels inside it are soft, 10 px outside and 6 px inside.
- **Cards** (D84): the dark grid. A bright card only for a real testimonial or partner.
- **Pointing at something** changes it by one small step (D63).
- **Plasma** is drawn in characters as the background (D91), always with faint fine horizontal bands, one value for all of them
  (D117, D155).
- **Thin line drawings** only for some graphics (D45).
- **What is shown is concrete**: real parts of the product, plain words (D88).

## Not designed yet
The decision pages, the conventions of the chat, the messages of a wave run and the consent window.
