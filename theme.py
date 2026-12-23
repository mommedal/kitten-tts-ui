"""Dark version of KittenML's official demo styling (see gradio_demo.py).

Same structure as the official theme/CSS - white-ground, near-black ink, 2 px outlines,
12 px radius, Source Sans 3, hover lift, cat-doodle backdrop - with the colours inverted.
"""

import gradio as gr

INK = "#F2F2F2"        # was #1A1A1A
SUB = "#9CA3AF"        # was #6B7280
GROUND = "#121212"     # was #FFFFFF
CARD = "#1B1B1B"       # was #FFFFFF
FIELD = "#232323"
BORDER = "#E6E6E6"     # was #1A1A1A

DARK_THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.neutral,
    secondary_hue=gr.themes.colors.neutral,
    neutral_hue=gr.themes.colors.neutral,
    font=[gr.themes.GoogleFont("Source Sans 3"), "-apple-system", "BlinkMacSystemFont", "sans-serif"],
).set(
    body_background_fill=GROUND,
    background_fill_primary=CARD,
    background_fill_secondary=FIELD,
    body_text_color=INK,
    body_text_color_subdued=SUB,
    block_background_fill=CARD,
    block_border_width="2px",
    block_border_color=BORDER,
    block_radius="12px",
    block_label_text_color=INK,
    block_title_text_color=INK,
    input_background_fill=FIELD,
    input_border_color=BORDER,
    input_border_width="2px",
    input_radius="10px",
    button_large_radius="12px",
    button_small_radius="10px",
    button_primary_background_fill=INK,
    button_primary_background_fill_hover="#FFFFFF",
    button_primary_text_color=GROUND,
    button_primary_border_color=BORDER,
    button_secondary_background_fill=CARD,
    button_secondary_background_fill_hover="#2A2A2A",
    button_secondary_text_color=INK,
    button_secondary_border_color=BORDER,
)

# PATTERN_URI is replaced at launch with the base64 cat-doodle SVG from gradio_demo.py.
DARK_CSS = f"""
body, .dark body {{ background: transparent !important; }}
.dark {{ --body-background-fill: {GROUND}; --background-fill-primary: {GROUND};
        --block-background-fill: {CARD}; --body-text-color: {INK};
        --border-color-primary: {BORDER}; }}

/* Dark ground. The cat-doodle pattern is the original dark SVG inverted to light
   strokes and laid over the ground at low opacity by a fixed layer. */
html, .dark html {{
  background-color: {GROUND} !important;
  background-image: none !important;
}}
html::before {{
  content: "";
  position: fixed;
  inset: 0;
  background-image: url("PATTERN_URI");
  background-repeat: repeat;
  background-size: 640px auto;
  filter: invert(1);
  opacity: 0.055;
  pointer-events: none;
  z-index: 0;
}}
body {{ position: relative; z-index: 1; }}
gradio-app {{ position: relative; z-index: 1; }}
gradio-app, .gradio-container, .app, .gradio-container > .main,
.gradio-container .main, .gradio-container .wrap.contain {{ background: transparent !important; }}
.gradio-container {{ width: 100% !important; max-width: 1150px !important; margin: 0 auto !important; }}
.gradio-container, .gradio-container * {{ letter-spacing: -0.01em; }}

/* the official logo is dark ink; invert it to light for the dark ground */
#kitten-header {{ display: flex; align-items: center; justify-content: center; gap: 14px;
                 padding: 8px 4px 0; }}
#kitten-header svg {{ height: 44px; width: auto; flex-shrink: 0; filter: invert(1); }}
#kitten-header .wordmark {{ font-size: 1.45rem; font-weight: 400; letter-spacing: -0.02em;
                           color: {INK}; line-height: 1.1; }}
#kitten-tagline {{ font-size: 1.15rem; font-weight: 300; line-height: 1.4; letter-spacing: -0.02em;
                  color: {INK}; max-width: 620px; margin: 6px auto 18px; text-align: center; }}
#kitten-tagline .sub {{ color: {SUB}; font-size: 0.86em; display: block; margin-top: 4px; }}
#kitten-footer a {{ color: {INK}; text-decoration: underline; text-underline-offset: 3px; }}
#kitten-status {{ color: {SUB}; font-size: .9rem; }}

/* the site's signature: a 2 px outline, 12 px radius, and a lift on hover */
.gradio-container .tabitem {{ border: 2px solid {BORDER} !important; border-radius: 12px !important;
                             padding: 12px !important; }}
button.lg, button.md, button.sm {{ font-weight: 500 !important; transition: transform .18s ease; }}
button.lg:hover, button.md:hover, button.sm:hover {{ transform: translateY(-2px); }}
.tab-wrapper button, .tab-nav button {{ font-weight: 400 !important; color: {SUB} !important;
                                       border-bottom: 2px solid transparent !important; }}
.tab-wrapper button.selected, .tab-nav button.selected {{
  color: {INK} !important; font-weight: 600 !important;
  border-bottom: 2px solid {INK} !important; }}
footer {{ display: none !important; }}
#kitten-footer {{ text-align: center; color: {SUB}; font-size: .87rem; padding: 18px 0 6px; }}

/* make sure native controls (checkboxes, dropdown carets, sliders) read on the dark ground */
input[type="checkbox"], input[type="radio"] {{ accent-color: {INK}; }}

/* Gradio paints the audio component's label strip white; keep it on the dark ground */
label[data-testid="block-label"] {{ background: transparent !important; color: {SUB} !important; }}

/* dropdown menus: Gradio paints the menu with --background-fill-primary (white) while
   the option text inherits our light ink. Keep the menu dark, outlined, and legible. */
.options {{
  background-color: {CARD} !important;
  border: 2px solid {BORDER} !important;
  border-radius: 12px !important;
  color: {INK} !important;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.6) !important;
  overflow: hidden;
}}
.options .option-list, .options ul, .options li {{
  background-color: transparent !important;
  color: {INK} !important;
}}
.options .item, .options li {{
  background-color: transparent !important;
  color: {INK} !important;
}}
.options .item:hover, .options .item.active, .options .item.selected,
.options li:hover, .options li.active, .options li.selected {{
  background-color: #2A2A2A !important;
  color: #FFFFFF !important;
}}
.selectizer-menu, .dropdown-menu, [role="listbox"] {{
  background-color: {CARD} !important;
  color: {INK} !important;
}}
"""
