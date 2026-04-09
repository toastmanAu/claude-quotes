# claude-quotes

Turn memorable Claude quotes into shareable quote-card meme images — straight from your Claude Code session.

**100% local. No API calls. No GPU. No text-mangling image models.**

Because diffusion models can't spell, and sometimes Claude says something worth saving.

![burgundy example](examples/falcon-512-absurd-burgundy.png)

## What it does

This is a [Claude Code plugin](https://docs.claude.com/en/docs/claude-code/plugins) that installs one skill: `quote-meme`. Once installed, you can tell Claude:

- *"meme that"* — Claude clips their most recent message and renders it.
- *"/quote-meme 'some quote'"* — Render a specific quote.
- *"turn that into a quote image in burgundy"* — Colour on request.

Claude will ask you what background colour you want (or just use `indigo` if you say "surprise me"), then render a 1600×900 PNG to `~/Pictures/quote-memes/`.

## How it works

A tiny Python script (`render.py`) uses [Pillow](https://pypi.org/project/Pillow/) to:

1. Draw a vertical gradient background (colour configurable, bottom auto-derived).
2. Overlay decorative smart quotes as background flourishes.
3. Fit the quote text into the canvas — auto-shrinks font to fit longer quotes, wraps to multiple lines.
4. Draw an italic attribution line below the quote.

No AI involved in the rendering step. Diffusion models famously mangle text; PIL does not. That's the whole point.

## Install

### Via Claude Code plugin system (recommended)

```
/plugin install toastmanAu/claude-quotes
```

### Manually

```bash
git clone https://github.com/toastmanAu/claude-quotes.git ~/claude-quotes
# then either symlink the skill into your skills dir:
ln -s ~/claude-quotes/skills/quote-meme ~/.claude/skills/quote-meme
# or copy it:
cp -r ~/claude-quotes/skills/quote-meme ~/.claude/skills/
```

Then restart your Claude Code session so the skill is picked up.

## Requirements

- Python 3.8+
- [Pillow](https://pypi.org/project/Pillow/): `pip install Pillow`
- A serif font. The script looks for DejaVu Serif, Liberation Serif, Noto Serif, Georgia, or Times, in that order. Falls back to PIL's default bitmap font if none are found (ugly but works).

On most Debian/Ubuntu/Fedora systems, DejaVu Serif is already installed. On macOS, Georgia is present by default. On Arch/Alpine you may need `ttf-dejavu` or similar.

## Colours

Named presets (the script auto-derives a darker gradient bottom for you):

| Name | Preview |
|---|---|
| `indigo` (default) | Deep blue-violet |
| `midnight` | Near-black navy |
| `forest` | Deep green |
| `burgundy` | Dark red |
| `slate` | Neutral grey-blue |
| `ocean` | Deep blue |
| `plum` | Dark purple |
| `charcoal` | Neutral dark |
| `rust` | Deep orange-red |
| `olive` | Dark yellow-green |

Or pass any `#rrggbb` hex code for custom colours.

## CLI usage (without Claude)

You can also run the renderer directly — it's a normal Python script:

```bash
python3 skills/quote-meme/render.py \
  --quote "The best code is the code you don't have to write." \
  --attribution "— some wise sage" \
  --bg forest \
  --out /tmp/quote.png
```

## Examples

See the [`examples/`](examples/) directory.

## Licence

MIT — see [LICENSE](LICENSE). Do whatever you want with it.

## Contributing

Issues and PRs welcome. Ideas on the backlog:

- `--style terminal` (monospace, green-on-black hacker aesthetic)
- `--style fancy` (optional ComfyUI-generated background for the aesthetic maxxers)
- Bundled DejaVu Serif for fully self-contained installs
- Auto-upload to social media (Mastodon/Bluesky) behind a `--post` flag

## Credits

Built with [Claude Code](https://claude.com/claude-code) in a single session. Meta, yes.
