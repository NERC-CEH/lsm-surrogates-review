# Surrogate-workflow diagrams

TikZ source of the workflow diagrams in the paper's appendix, one `standalone` document each.
Shared styles are in `tikzstyles.tex`.

| File | Workflow |
| --- | --- |
| `A1_oneshot_emulation.tex` | Emulator fitted once to a fixed ensemble |
| `A2_adaptive_emulation.tex` | Emulator refitted as the model is run at points it chooses |
| `B_reduced_order.tex` | Reduced-order model built offline from snapshots |
| `C_online_coupled.tex` | Surrogate inside the model's time loop |
| `D_forward_emulator.tex` | Emulator replaces the model's forward map |

Needs [just](https://github.com/casey/just), a TeX distribution with LuaLaTeX, `latexmk` and the `standalone` class, and `pdftoppm` for PNG.

```sh
just        # write the PDFs to ../_outputs/
just png    # also PNG at 300 dpi
```
