# The Last Transmission

Portable escape room in a briefcase by Jonathan Tumalle.

The self-guided game combines joystick waveform matching, a directly sensed decoder wheel, and a physical cable patch panel. The receiver reveals two diagnostic records. Players use them to deduce the wheel setting, then press the dial to reveal both encrypted dispatch pages on the Mini PiTFT. They decode the dispatch and connect the transmitter ports.

## Design documents

- [End-to-end Pi application](end-to-end/README.md) — setup, controls, and verification for a single physical playthrough.
- [Fabrication files](fabrication/README.md) — printable encoder hub, laser-cut plates, fit coupons, and assembly instructions.

- [Working waveform receiver](waveform/README.md) — Pi joystick implementation and arrow key browser simulator using the same player display.
- [Printable paper prototype](paper-prototype/README.md) — player templates and a separate facilitator guide for testing the diagnostic clues, decoder, and patch panel.
- [Paper prototype feedback](paper-prototype/test-notes.md) — positive initial feedback and the resulting focus on essential clue presentation.
- [Current interaction storyboard](receiver-decoder-storyboard.md) — diagnostic record recovery, wheel deduction, dispatch unlocking, and the final patch puzzle.
- [Illustrated design specification](design-document.md) — current revision, with setup, interactions, wiring, parts, reset, and validation plans.
- [Concept and paper test worksheet](01-concept-and-paper-test.md) — earlier planning worksheet, retained as process history.
- [Diagram assets](design-assets/) — editable SVGs referenced by the Markdown document.

## Status

Design revision 5, with paper test feedback recorded November 18 2026. Jonathan reports that the paper experiment worked and made sense to players. The main feedback is to develop the presentation of essential clues for the final design. Hardware implementation and testing are the next focus. Diagrams are explanatory, not final fabrication templates. Encoder detents and coupling, waveform readability, and patch cable sensing are the first bench checks.

## Implementation plan for the Hosyond build

The 7-inch Hosyond is the lid display. The Pi 5 with its Active Cooler stays in the receiver, and the bench-tested GeeekPi splitter connects the Mini PiTFT and the patch harness. The Hosyond already shows the Pi desktop. Showing the game on it is the remaining display software work.

1. **Verify the current game on the bench.** Run a complete session on the Mini PiTFT with the splitter, joystick, encoder, Transmit button, and patch harness connected. Keep the existing GPIO assignments, series resistors, and Qwiic chain. Verify all eight jacks and both navigation buttons. [Pi setup and wiring](end-to-end/README.md#hardware-and-launch)
2. **Fit the case around the short HDMI lead.** Dry-fit the Hosyond low on the left of the lid, with room on its right for HDMI and USB and room at the Pi for the straight adapter. With the real plugs connected, cycle the lid from closed to its stop. Mark the removable screen rails once the cable clears the hinge and controls at every angle. Mount the existing speaker behind the front-left grille. Start with the mic on the Pi and move it only if a recording from the player position sounds muffled or picks up too much fan or speaker noise. [Case assembly and cable route](fabrication/case/README.md#assemble-and-fit)
3. **Add an HDMI game display option.** Keep the existing game state and physical controls. Add a selectable fullscreen HDMI output alongside the current SPI output, then adapt the renderer for the Hosyond's 1024 × 600 screen. Check waveform, dispatch, and report text from the player position. Keep the Mini PiTFT buttons for navigation and the SPI launch option as a fallback. Touch can be deferred. [Game launcher](end-to-end/run.py) · [Current renderer](end-to-end/screen.py)
4. **Test the assembled build.** Run all three puzzles, a spoken report, the two-button report fallback, and reset. Check that sound goes to the intended speaker when HDMI is connected. Confirm a cold start reaches the game on the selected display and the lid closes over the controls with the patch leads removed. If HDMI game output is still pending at demo time, run the session on the Mini PiTFT.

## Editing and diagram generation

Edit `design-document.md` directly; it is the authoritative design document. To regenerate the seven SVG diagrams, run `python3 "Final Project/generate_design_diagrams.py"` from the repository root. The script uses only the Python standard library and checks the example patch solution, decoder angles, and Markdown diagram references. It does not overwrite the document, control hardware, or run the game.

The current design documents subsequent AI assisted development. Independently created initial sketches should be archived separately as required by the course rubric.
