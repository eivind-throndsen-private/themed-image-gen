# Themed Image Generation Toolkit - Simplified Design
**Date:** 2026-02-04
**Author:** Eivind Throndsen
**Purpose:** Simple wrapper around nano-banana for themed batch image generation

---

## Overview

A lightweight toolkit that combines theme definitions with image specifications to generate coherent sets of themed images using `nano-banana`.

**Core Idea:** Define visual style once, apply to many images. Generate same content in multiple styles.

**Based on:** Proven workflow from tax-legal workshop (48 slides × 5 styles = 240 images)

---

## Quick Start

```bash
# 1. Create a theme
cat > themes/corporate.json << 'EOF'
{
  "name": "corporate-nordic",
  "description": "Nordic minimalist professional style",
  "prompt": "Nordic 'serious-but-playful' professional aesthetic; Scandinavian minimalism; clean layout; lots of negative space; warm terracotta and soft blue palette; crisp typography; calm trustworthy tone"
}
EOF

# 2. Create image spec
cat > specs/workshop.json << 'EOF'
{
  "name": "workshop-slides",
  "images": [
    {
      "id": "slide-01",
      "title": "Unknown Territory",
      "prompt": "Explorer holding compass at edge of foggy landscape, sense of frontier"
    },
    {
      "id": "slide-02",
      "title": "Double Loop Learning",
      "prompt": "Two concentric circles with arrows showing iteration cycles"
    }
  ]
}
EOF

# 3. Generate
./generate.py --spec specs/workshop.json --theme themes/corporate.json --output output/
```

**Result:** Images in `output/corporate-nordic/slide-01.png`, `output/corporate-nordic/slide-02.png`

---

## Theme Format

Simple 3-field JSON:

```json
{
  "name": "theme-identifier",
  "description": "Human-readable description",
  "prompt": "Complete style instructions that will be prepended to each image prompt"
}
```

**Example:** `themes/keith-haring.json`
```json
{
  "name": "keith-haring",
  "description": "Bold line art pop art style",
  "prompt": "Keith Haring style pop art: bold black outlines, radiant lines, energetic dancing figures, street art aesthetic, vibrant neon colors (electric yellow, hot pink, bright orange), social activism themes. DO NOT include text labels. DO NOT use realistic shading."
}
```

**Tips:**
- Put complete style description in `prompt` field
- Include color palette inline
- Add "DO NOT" instructions at end
- Keep `name` as kebab-case identifier

---

## Image Spec Format

Simple list of images:

```json
{
  "name": "spec-identifier",
  "images": [
    {
      "id": "unique-id",
      "title": "Human readable title",
      "prompt": "Semantic content description (theme-agnostic)"
    }
  ]
}
```

**Example:** `specs/marketing.json`
```json
{
  "name": "product-launch",
  "images": [
    {
      "id": "hero-main",
      "title": "Main Hero Image",
      "prompt": "Smartphone floating in space with glowing screen, premium futuristic vibe"
    },
    {
      "id": "feature-camera",
      "title": "Camera Feature",
      "prompt": "Close-up of camera lenses with light rays, technical precision"
    }
  ]
}
```

**Tips:**
- Keep prompts theme-agnostic (describe WHAT, not HOW)
- Use descriptive IDs (will be in filenames)
- Title is for humans (logged during generation)

---

## Usage

### Basic Generation

```bash
# Single theme
./generate.py --spec specs/workshop.json \
              --theme themes/corporate.json \
              --output output/

# Multiple themes (same images, different styles)
./generate.py --spec specs/workshop.json \
              --themes themes/corporate.json,themes/keith-haring.json,themes/miami-vice.json \
              --output output/
```

### Dry Run (Preview Prompts)

```bash
# See final prompts without generating
./generate.py --spec specs/workshop.json \
              --theme themes/corporate.json \
              --dry-run
```

### Selective Generation

```bash
# Generate specific images only
./generate.py --spec specs/workshop.json \
              --theme themes/corporate.json \
              --ids slide-01,slide-05,slide-10 \
              --output output/
```

---

## Output Organization

```
output/
├── corporate-nordic/
│   ├── slide-01.png
│   ├── slide-02.png
│   └── slide-03.png
├── keith-haring/
│   ├── slide-01.png
│   ├── slide-02.png
│   └── slide-03.png
└── generation-log.txt
```

**Naming pattern:** `{output}/{theme-name}/{image-id}.png`

---

## How It Works

1. Load theme JSON → extract style prompt
2. Load spec JSON → get list of images
3. For each image:
   - Combine: `theme.prompt + " " + image.prompt`
   - Call: `nano-banana` with combined prompt
   - Save: `output/{theme.name}/{image.id}.png`
4. Log progress and any errors

**That's it.** Simple orchestration wrapper.

---

## Implementation

### File Structure

```
themed-image-gen/
├── generate.py          # Main script (~150 lines)
├── themes/              # Theme definitions
│   ├── corporate-nordic.json
│   ├── keith-haring.json
│   └── miami-vice.json
├── specs/               # Image specifications
│   └── workshop.json
├── templates/           # Example files to copy
│   ├── theme-template.json
│   └── spec-template.json
├── output/              # Generated images
├── requirements.txt     # Just: click, colorama
└── README.md
```

### Core Script (generate.py)

**Pseudocode:**
```python
import json
import subprocess
from pathlib import Path

def load_json(path):
    """Load and parse JSON file"""
    return json.loads(Path(path).read_text())

def generate_image(combined_prompt, output_path):
    """Call nano-banana to generate image"""
    subprocess.run([
        "nano-banana",
        combined_prompt,
        "--output", output_path
    ])

def main(spec_path, theme_paths, output_dir, dry_run=False, ids=None):
    """Main generation logic"""
    spec = load_json(spec_path)

    for theme_path in theme_paths:
        theme = load_json(theme_path)
        theme_output = Path(output_dir) / theme["name"]
        theme_output.mkdir(parents=True, exist_ok=True)

        for image in spec["images"]:
            # Skip if filtering by IDs
            if ids and image["id"] not in ids:
                continue

            # Combine prompts
            final_prompt = f'{theme["prompt"]}. {image["prompt"]}'
            output_path = theme_output / f'{image["id"]}.png'

            print(f'Generating {theme["name"]}/{image["id"]}: {image["title"]}')

            if dry_run:
                print(f'  Prompt: {final_prompt}')
            else:
                generate_image(final_prompt, output_path)
                print(f'  ✓ Saved to {output_path}')

if __name__ == "__main__":
    # CLI argument parsing with click
    # Call main()
```

---

## Examples

### Example 1: Workshop Presentation

**Goal:** Generate 10 slides in 3 visual styles

**Workflow:**
```bash
# 1. Create spec with 10 images
nano specs/workshop.json
# ... add 10 images ...

# 2. Generate with 3 themes
./generate.py --spec specs/workshop.json \
              --themes themes/corporate.json,themes/keith-haring.json,themes/miami-vice.json \
              --output output/workshop/

# 3. Review in Finder
open output/workshop/
```

**Result:** 30 images (10 × 3 themes) organized by theme

---

### Example 2: Social Media Variants

**Goal:** Test 3 brand styles for product launch post

**Workflow:**
```bash
# 1. Create spec with 1 image
echo '{
  "name": "product-launch",
  "images": [{
    "id": "hero",
    "title": "Product Launch Hero",
    "prompt": "Smartphone with glowing screen floating in space, celebration vibe"
  }]
}' > specs/launch.json

# 2. Generate with 3 themes
./generate.py --spec specs/launch.json \
              --themes themes/bold.json,themes/minimal.json,themes/playful.json \
              --output output/launch-test/

# 3. Compare in Preview
open output/launch-test/*/hero.png
```

**Result:** 3 variants to A/B test

---

### Example 3: Regenerate Single Image

**Goal:** Regenerate one image that didn't turn out well

**Workflow:**
```bash
# Regenerate just slide-07 in keith-haring style
./generate.py --spec specs/workshop.json \
              --theme themes/keith-haring.json \
              --ids slide-07 \
              --output output/workshop/
```

**Result:** Overwrites `output/workshop/keith-haring/slide-07.png`

---

## Templates

### Template: Theme

`templates/theme-template.json`
```json
{
  "name": "my-theme-name",
  "description": "Brief description of visual style",
  "prompt": "Complete style instructions here. Include: visual style, color palette, mood, composition, technical instructions. Add DO NOT instructions at end."
}
```

### Template: Spec

`templates/spec-template.json`
```json
{
  "name": "my-project-name",
  "images": [
    {
      "id": "image-01",
      "title": "Descriptive Title",
      "prompt": "Semantic content description (what to show, not how to show it)"
    },
    {
      "id": "image-02",
      "title": "Another Image",
      "prompt": "Another content description"
    }
  ]
}
```

---

## Tips & Best Practices

### Theme Writing Tips

1. **Be specific:** "warm terracotta brown" > "brown"
2. **Include DO NOTs:** Tell it what to avoid
3. **Test with one image first:** Iterate on theme prompt
4. **Reuse successful themes:** Build a library

### Spec Writing Tips

1. **Keep prompts theme-agnostic:** Describe content, not style
2. **Use consistent language:** Makes prompts predictable
3. **Start small:** Test with 2-3 images before generating 50
4. **Descriptive IDs:** You'll see them in logs and filenames

### Workflow Tips

1. **Test themes first:** Generate 1-2 images, validate style
2. **Use dry-run:** Check combined prompts look right
3. **Batch similar content:** Group images logically in specs
4. **Version control themes:** Git is perfect for JSON files

---

## Troubleshooting

**Images don't match theme:**
- Check combined prompt with `--dry-run`
- Make theme prompt more specific
- Add DO NOT instructions

**Prompts too long:**
- Simplify theme prompt (keep essentials)
- nano-banana will handle token limits

**Need to regenerate:**
- Just run generate again (overwrites)
- Or use `--ids` to regenerate specific images

**Want to filter images:**
- Edit the spec JSON to comment out images
- Or use `--ids` flag

---

## Future Additions (When Needed)

**If you actually need them:**
- Add aspect ratio support (pass to nano-banana)
- Add retry logic for failed generations
- Add progress bar for large batches
- Add filtering by tags/categories (extend spec schema)
- Add interactive theme creator
- Add comparison HTML generator

**Principle:** Add features when you need them, not before.

---

## Summary

**What it is:**
- Simple wrapper around nano-banana
- Separates content (specs) from style (themes)
- Enables batch generation and theme variants

**What it's not:**
- Not a complex framework
- Not provider-agnostic
- Not trying to solve every use case

**Perfect for:**
- Generating presentation slides in multiple styles
- Creating marketing asset variants
- Producing educational diagrams with consistent style
- A/B testing visual approaches

**Core value:**
Define style once, apply to many images. Generate same content in different styles.

---

**End of Simplified Design**
