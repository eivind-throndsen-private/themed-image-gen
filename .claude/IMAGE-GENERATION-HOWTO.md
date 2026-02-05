# Image Generation How-To

Quick reference for generating themed images in this project.

## Core Command Pattern

```bash
./generate.py --spec specs/SPEC_NAME.json \
              --theme themes/THEME_NAME.json \
              --output output/
```

## Current Project Setup

### Available Specs
- `specs/workshop-slides.json` - AI workshop presentation slides (6 images)
- `specs/onboarding-figures.json` - Onboarding illustrations

### Available Themes
- `themes/impressionist-reverie.json` - French Impressionist aesthetic
- `themes/corporate-nordic.json` - Nordic minimalist professional (has palette)
- `themes/miami-vice.json` - Retro 80s neon aesthetic (has palette)
- `themes/keith-haring.json` - Pop art bold lines
- `themes/golden-harvest.json` - Warm autumnal tones
- `themes/maccenture.json` - Corporate consulting style
- `themes/temu-mckinsey.json` - Alternative corporate style
- `themes/bumper-crop.json` - Agricultural harvest theme

## Common Workflows

### Generate All Images for Workshop

**Single theme:**
```bash
./generate.py --spec specs/workshop-slides.json \
              --theme themes/impressionist-reverie.json \
              --output output/
```

**Multiple themes (for comparison):**
```bash
./generate.py --spec specs/workshop-slides.json \
              --themes themes/impressionist-reverie.json,themes/corporate-nordic.json,themes/miami-vice.json \
              --output output/
```

### Preview Before Generating

Always test with dry-run first:
```bash
./generate.py --spec specs/workshop-slides.json \
              --theme themes/impressionist-reverie.json \
              --dry-run
```

### Regenerate Specific Slides

```bash
# Only regenerate slides 1, 3, and 5
./generate.py --spec specs/workshop-slides.json \
              --theme themes/impressionist-reverie.json \
              --ids slide-01-unknown-territory,slide-03-context-windows,slide-05-grounding \
              --output output/
```

### Create New Theme

```bash
# Copy template
cp templates/theme-template.json themes/my-new-theme.json

# Edit it
code themes/my-new-theme.json

# Test with one slide
./generate.py --spec specs/workshop-slides.json \
              --theme themes/my-new-theme.json \
              --ids slide-01-unknown-territory \
              --output output/test/
```

### Add Palette to Theme

If you have reference colors:
```bash
# Save palette image with matching name
# themes/my-theme.json → themes/my-theme-palette.png or .jpg

# It will be auto-detected and used
./generate.py --spec specs/workshop-slides.json \
              --theme themes/my-theme.json \
              --output output/
```

## Output Structure

```
output/
├── impressionist-reverie/
│   ├── slide-01-unknown-territory.png
│   ├── slide-02-double-loop-learning.png
│   ├── slide-03-context-windows.png
│   ├── slide-04-markdown-superiority.png
│   ├── slide-05-grounding.png
│   ├── slide-06-double-loop-learning.png
│   └── archive/                    # Old versions automatically archived
├── corporate-nordic/
│   └── ...
└── generation-log.jsonl            # Tracks all generations with prompts
```

## Recent Generations

### 2026-02-05: Workshop Slides - Impressionist Reverie
```bash
./generate.py --spec specs/workshop-slides.json \
              --theme themes/impressionist-reverie.json \
              --output output/
```
- Generated all 6 workshop slides successfully
- Theme: French Impressionist aesthetic with emphasis on light, movement, and visible brushwork
- Output: `output/impressionist-reverie/`

## Tips & Tricks

1. **Always dry-run first** - Check combined prompts before generating
2. **Start with one image** - Test themes with `--ids` filter before full batch
3. **Archive is automatic** - Old images are saved to `archive/` with timestamps
4. **Prompt tracking** - Check `generation-log.jsonl` for prompt history
5. **Theme testing** - Create minimal spec for quick theme validation
6. **Batch comparison** - Use `--themes` (plural) to generate same content in multiple styles

## Dependencies

- Python 3.x with `click` (`pip install -r requirements.txt`)
- `nano-banana` CLI tool (must be in PATH)

## Troubleshooting

**Images don't match theme:**
```bash
# Check the combined prompt
./generate.py --spec specs/X.json --theme themes/Y.json --dry-run
```

**Need to see what changed:**
```bash
# Check generation log for prompt diffs
cat output/generation-log.jsonl | grep "slide-01"
```

**Quick theme test:**
```bash
# Generate just one slide
./generate.py --spec specs/workshop-slides.json \
              --theme themes/new-theme.json \
              --ids slide-01-unknown-territory \
              --output output/test/
```

## Full Documentation

See `CLAUDE.md` in project root for complete documentation.
