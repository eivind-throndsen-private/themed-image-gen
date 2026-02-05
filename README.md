# Themed Image Generation Toolkit

Simple wrapper around `nano-banana` for themed batch image generation.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Make script executable
chmod +x generate.py

# 3. Generate images
./generate.py --spec specs/workshop-slides.json \
              --theme themes/corporate-nordic.json \
              --output output/
```

## What It Does

Separates **content** (what to show) from **style** (how to show it):

- **Themes** define visual style once
- **Specs** define semantic content for multiple images
- **Generate** combines them to create themed image sets

**Example:** Generate 5 workshop slides in 3 different visual styles = 15 images

## File Formats

### Theme (JSON)

```json
{
  "name": "corporate-nordic",
  "description": "Nordic minimalist professional style",
  "prompt": "Nordic minimalism; clean layout; soft colors; DO NOT use clutter"
}
```

### Spec (JSON)

```json
{
  "name": "workshop-slides",
  "images": [
    {
      "id": "slide-01",
      "title": "Unknown Territory",
      "prompt": "Explorer holding compass at edge of foggy landscape"
    }
  ]
}
```

## Usage

### Basic Generation

```bash
# Single theme
./generate.py --spec specs/workshop-slides.json \
              --theme themes/corporate-nordic.json \
              --output output/

# Multiple themes (same content, different styles)
./generate.py --spec specs/workshop-slides.json \
              --themes themes/corporate-nordic.json,themes/keith-haring.json,themes/miami-vice.json \
              --output output/
```

### Preview Prompts (Dry Run)

```bash
./generate.py --spec specs/workshop-slides.json \
              --theme themes/corporate-nordic.json \
              --dry-run
```

### Generate Specific Images

```bash
./generate.py --spec specs/workshop-slides.json \
              --theme themes/corporate-nordic.json \
              --ids slide-01,slide-03,slide-05 \
              --output output/
```

## Output Structure

```
output/
├── corporate-nordic/
│   ├── slide-01-unknown-territory.png
│   ├── slide-02-double-loop-learning.png
│   └── slide-03-context-windows.png
├── keith-haring/
│   ├── slide-01-unknown-territory.png
│   ├── slide-02-double-loop-learning.png
│   └── slide-03-context-windows.png
└── miami-vice/
    ├── slide-01-unknown-territory.png
    ├── slide-02-double-loop-learning.png
    └── slide-03-context-windows.png
```

## Creating New Content

### Create Theme

Copy template and customize:

```bash
cp templates/theme-template.json themes/my-theme.json
# Edit themes/my-theme.json with your style
```

**Tips:**
- Be specific with colors: "warm terracotta brown" > "brown"
- Include DO NOT instructions
- Test with 1-2 images first

### Create Spec

Copy template and add images:

```bash
cp templates/spec-template.json specs/my-project.json
# Edit specs/my-project.json with your images
```

**Tips:**
- Keep prompts theme-agnostic (describe WHAT, not HOW)
- Use descriptive IDs (they become filenames)
- Start small (2-3 images) to test workflow

## Examples

### Example 1: Workshop Slides in Multiple Styles

```bash
./generate.py --spec specs/workshop-slides.json \
              --themes themes/corporate-nordic.json,themes/keith-haring.json,themes/miami-vice.json \
              --output output/workshop/

# Result: 5 slides × 3 themes = 15 images
```

### Example 2: A/B Test Social Media Post

```bash
# Create simple spec with 1 image
echo '{
  "name": "hero-test",
  "images": [{
    "id": "hero",
    "title": "Hero Image",
    "prompt": "Smartphone with glowing screen, futuristic vibe"
  }]
}' > specs/hero-test.json

# Generate with 2 themes
./generate.py --spec specs/hero-test.json \
              --themes themes/corporate-nordic.json,themes/miami-vice.json \
              --output output/ab-test/

# Compare
open output/ab-test/*/hero.png
```

### Example 3: Regenerate One Image

```bash
# Just regenerate slide-03
./generate.py --spec specs/workshop-slides.json \
              --theme themes/keith-haring.json \
              --ids slide-03 \
              --output output/workshop/
```

## Workflow Tips

1. **Test themes first:** Generate 1-2 images to validate style
2. **Use dry-run:** Check combined prompts before generating
3. **Start small:** Test with subset before generating full batch
4. **Version control:** Git tracks JSON files perfectly

## Troubleshooting

**Images don't match theme:**
- Check combined prompt with `--dry-run`
- Make theme prompt more specific
- Add DO NOT instructions

**nano-banana not found:**
- Ensure nano-banana is installed and in PATH

**Need to regenerate:**
- Just run generate again (overwrites existing)
- Or use `--ids` to regenerate specific images

## Directory Structure

```
themed-image-gen/
├── generate.py              # Main script
├── themes/                  # Theme definitions
│   ├── corporate-nordic.json
│   ├── keith-haring.json
│   └── miami-vice.json
├── specs/                   # Image specifications
│   └── workshop-slides.json
├── templates/               # Templates to copy
│   ├── theme-template.json
│   └── spec-template.json
├── output/                  # Generated images (gitignored)
├── requirements.txt
└── README.md
```

## License

MIT
