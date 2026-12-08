# The Last Transmission

Portable escape room in a briefcase by Jonathan Tumalle.

Press the green button to start the self-guided exhibit game. Match two waves
on the receiver, use the two diagnostic records to solve the decoder, then
patch the transmitter with both dispatches visible on the lid display.

## Design documents

- [End-to-end Pi application](end-to-end/README.md) — setup, controls, and verification for a single physical playthrough.
- [Fabrication files](fabrication/README.md) — printable encoder hub, laser-cut plates, fit coupons, and assembly instructions.

- [Working waveform receiver](waveform/README.md) — Pi joystick implementation and arrow key browser simulator using the same player display.
- [Printable paper prototype](paper-prototype/README.md) — player templates and a separate facilitator guide for testing the diagnostic clues, decoder, and patch panel.
- [Paper prototype feedback](paper-prototype/test-notes.md) — positive initial feedback and the resulting focus on essential clue presentation.
- [Current interaction storyboard](receiver-decoder-storyboard.md) — diagnostic record recovery, wheel deduction, dispatch unlocking, and the final patch puzzle.
- [Illustrated design specification](design-document.md) — prototype design with setup, interactions, wiring, parts, and validation plans.
- [Concept and paper test worksheet](01-concept-and-paper-test.md) — earlier planning worksheet, retained as process history.
- [Diagram assets](design-assets/) — editable SVGs referenced by the Markdown document.

## Exhibit setup

The 7-inch Hosyond is the main lid display. The smaller receiver screen shows
the waves and has two physical buttons for reporting and reset. The Pi 5 and
GPIO splitter connect the receiver display and the patch harness. For startup,
timing, and wheel calibration, see the [game instructions](end-to-end/README.md).
For mounting and cable clearance, see the [case assembly guide](fabrication/case/README.md).

## Editing and diagram generation

Edit `design-document.md` directly; it is the authoritative design document. To regenerate the seven SVG diagrams, run `python3 "Final Project/generate_design_diagrams.py"` from the repository root. The script uses only the Python standard library and checks the example patch solution, decoder angles, and Markdown diagram references. It does not overwrite the document, control hardware, or run the game.

The current design documents subsequent AI assisted development. Independently created initial sketches should be archived separately as required by the course rubric.
