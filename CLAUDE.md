# Themed Image Generation Instructions

## Overview

This project uses `generate.py` to create themed images by combining:
- **Themes** (visual style) - JSON files in `themes/`
- **Specs** (image content) - JSON files in `specs/`
- **nano-banana** - Image generation CLI tool

## Quick Reference: Generate Images

### Single Image, Single Theme

```bash
./generate.py --spec specs/your-spec.json \
              --theme themes/your-theme.json \
              --output output/
```

### Multiple Images, Single Theme

```bash
# Create a spec with multiple images
./generate.py --spec specs/workshop-slides.json \
              --theme themes/corporate-nordic.json \
              --output output/
```

### Single Image, Multiple Themes

```bash
./generate.py --spec specs/your-spec.json \
              --themes themes/corporate-nordic.json,themes/miami-vice.json,themes/keith-haring.json \
              --output output/
```

### Multiple Images, Multiple Themes

```bash
# Generates N images × M themes = N×M total images
./generate.py --spec specs/workshop-slides.json \
              --themes themes/corporate-nordic.json,themes/miami-vice.json,themes/keith-haring.json \
              --output output/
```

## Workflow for Generating Images

### Step 1: Create or Select a Spec

A spec defines **WHAT** to generate (content, not style).

**Option A: Use existing spec**
```bash
ls specs/  # See available specs
```

**Option B: Create new spec**
```bash
# Copy template
cp templates/spec-template.json specs/my-project.json

# Edit with your images (use code editor)
code specs/my-project.json
```

**Spec format:**
```json
{
  "name": "project-name",
  "images": [
    {
      "id": "image-01",
      "title": "Descriptive Title",
      "prompt": "Theme-agnostic description of what to show",
      "aspect_ratio": "16:9"  // Optional: "16:9", "4:3", "1:1", etc.
    }
  ]
}
```

**Tips:**
- Use descriptive IDs (they become filenames)
- Keep prompts theme-agnostic (describe WHAT, not HOW)
- Add aspect_ratio if needed (optional field)

### Step 2: Create or Select Themes

A theme defines **HOW** to generate (visual style).

**Option A: Use existing theme**
```bash
ls themes/  # See available themes
```

**Option B: Create new theme**
```bash
# Copy template
cp templates/theme-template.json themes/my-theme.json

# Edit with your style
code themes/my-theme.json
```

**Theme format:**
```json
{
  "name": "theme-slug",
  "description": "Human-readable description",
  "prompt": "Detailed style instructions; include DO NOT instructions; be specific with colors"
}
```

**Optional: Add palette file**
Place a palette image (PNG or JPG) with the same base name:
```bash
themes/my-theme.json
themes/my-theme-palette.png  # Auto-detected and used
```

### Step 3: Preview Before Generating (Recommended)

```bash
./generate.py --spec specs/my-project.json \
              --theme themes/my-theme.json \
              --dry-run
```

This shows the combined prompts without generating images.

### Step 4: Generate Images

```bash
./generate.py --spec specs/my-project.json \
              --theme themes/my-theme.json \
              --output output/
```

**Output structure:**
```
output/
└── theme-name/
    ├── image-01.png
    ├── image-02.png
    └── image-03.png
```

## Advanced Usage

### Generate Specific Images Only

```bash
# Only regenerate specific IDs
./generate.py --spec specs/workshop-slides.json \
              --theme themes/corporate-nordic.json \
              --ids slide-01,slide-03,slide-05 \
              --output output/
```

### Compare Multiple Themes

```bash
# Generate same images in different themes
./generate.py --spec specs/hero-image.json \
              --themes themes/corporate-nordic.json,themes/miami-vice.json,themes/keith-haring.json \
              --output output/comparison/

# View results
open output/comparison/*/hero-image.png
```

### Batch Generation

```bash
# Generate full slide deck in multiple themes
./generate.py --spec specs/workshop-slides.json \
              --themes themes/corporate-nordic.json,themes/miami-vice.json \
              --output output/workshop-batch/

# Result: 10 slides × 2 themes = 20 images
```

## Generation Features

### Automatic Archiving

When regenerating an image that already exists:
- Existing file is moved to `archive/` subdirectory
- Timestamped filename: `image-01-2026-02-05-14-30.png`
- New image is generated in its place

### Prompt Change Detection

The tool tracks prompts in `generation-log.jsonl` and shows diffs when regenerating:
```
📝 Prompt changed since last generation:
   - Old instruction removed
   + New instruction added
```

### Palette Support

If you have a reference image with colors you want to match:
1. Save it as `themes/theme-name-palette.png` (or .jpg)
2. The tool auto-detects and uses it with `nano-banana --palette`

## Troubleshooting

### Images don't match theme

**Solution:** Check combined prompt
```bash
./generate.py --spec specs/my-spec.json \
              --theme themes/my-theme.json \
              --dry-run
```
Make theme prompt more specific or add DO NOT instructions.

### Need to regenerate one image

**Solution:** Use `--ids` filter
```bash
./generate.py --spec specs/my-spec.json \
              --theme themes/my-theme.json \
              --ids problematic-image \
              --output output/
```

### Want to test theme quickly

**Solution:** Create minimal spec
```bash
echo '{
  "name": "theme-test",
  "images": [{
    "id": "test",
    "title": "Theme Test",
    "prompt": "Simple landscape with mountains and lake"
  }]
}' > specs/theme-test.json

./generate.py --spec specs/theme-test.json \
              --theme themes/your-new-theme.json \
              --output output/test/
```

## Examples in This Project

### Available Themes

```bash
ls themes/
```

Current themes include:
- `corporate-nordic.json` - Nordic minimalist professional style
- `miami-vice.json` - Retro 80s neon aesthetic
- `keith-haring.json` - Pop art bold lines
- `golden-harvest.json` - Warm autumnal tones
- `impressionist-reverie.json` - Impressionist painting style
- And more...

### Available Specs

```bash
ls specs/
```

Check existing specs for examples of multi-image projects.

## Best Practices

1. **Start small:** Test with 1-2 images before generating full batches
2. **Use dry-run:** Always preview prompts first with `--dry-run`
3. **Version control:** Git tracks JSON files, perfect for iterating
4. **Descriptive IDs:** Use clear IDs like `hero-image` not `img-001`
5. **Separate concerns:** Keep content (spec) and style (theme) separated
6. **Test themes:** Generate one test image to validate style before batch

## Common Workflows

### A/B Test Visual Styles

```bash
# Generate same content in different themes for comparison
./generate.py --spec specs/marketing-hero.json \
              --themes themes/corporate-nordic.json,themes/miami-vice.json \
              --output output/ab-test/
```

### Create Presentation Deck

```bash
# 1. Create spec with all slides
code specs/presentation-slides.json

# 2. Test with one theme
./generate.py --spec specs/presentation-slides.json \
              --theme themes/corporate-nordic.json \
              --output output/presentation/

# 3. If satisfied, generate in multiple themes
./generate.py --spec specs/presentation-slides.json \
              --themes themes/corporate-nordic.json,themes/impressionist-reverie.json \
              --output output/presentation/
```

### Iterate on Single Image

```bash
# 1. Generate initial version
./generate.py --spec specs/hero.json \
              --theme themes/my-theme.json \
              --output output/

# 2. Tweak prompt in specs/hero.json

# 3. Regenerate (old version auto-archived)
./generate.py --spec specs/hero.json \
              --theme themes/my-theme.json \
              --output output/
```

## Required Dependencies

- Python 3.x with `click` library (`pip install -r requirements.txt`)
- `nano-banana` CLI tool (must be in PATH)

## File Locations

- Themes: `themes/*.json` (with optional `themes/*-palette.{png,jpg}`)
- Specs: `specs/*.json`
- Templates: `templates/theme-template.json`, `templates/spec-template.json`
- Output: `output/` (gitignored)
- Generation log: `output/generation-log.jsonl`
- Archives: `output/theme-name/archive/`
