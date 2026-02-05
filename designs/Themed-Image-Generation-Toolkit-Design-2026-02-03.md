# Themed Image Generation Toolkit: Design Specification

**Version:** 1.0
**Date:** 2026-02-03
**Author:** Eivind Throndsen
**Purpose:** Complete design for a toolkit enabling creation of coherent themed image sets from JSON specifications

---

## Executive Summary

This document specifies a complete toolkit for generating coherent themed images from simple JSON specifications. The toolkit enables users to:

1. Define one or more graphical themes (visual styles)
2. Specify a set of images with semantic content
3. Generate images that adhere to selected theme(s) using AI image generation

**Key Innovation:** Separation of concerns between semantic content (what to show) and visual style (how to show it), enabling rapid iteration and A/B testing of visual approaches.

**Based on:** Proven workflow from AI Workshop project (tax-legal-2026-01), which successfully generated 48 slides in 5+ distinct visual styles (Vend Corporate, Miami Vice, SNES, Pre-Raphaelite, Keith Haring).

---

## Table of Contents

1. [System Architecture](#system-architecture)
2. [File Formats & Schemas](#file-formats--schemas)
3. [Core Components](#core-components)
4. [Workflow](#workflow)
5. [Tool Specifications](#tool-specifications)
6. [Implementation Roadmap](#implementation-roadmap)
7. [Usage Examples](#usage-examples)
8. [Testing Strategy](#testing-strategy)
9. [Future Enhancements](#future-enhancements)

---

## System Architecture

### Design Principles

1. **Separation of Concerns**
   - Semantic content (what) separate from visual style (how)
   - Themes are reusable across projects
   - Image specifications are theme-agnostic

2. **Declarative Configuration**
   - All inputs defined in JSON (human-readable, version-controllable)
   - No hardcoded values in scripts
   - Clear, validatable schema

3. **Iterative Refinement**
   - Generate small batches first (1-5 images)
   - Review and validate before full batch
   - Regenerate individual images without re-running entire set

4. **Multi-Provider Support**
   - Initially: Google Vertex AI (Gemini 3 Pro Image)
   - Future: OpenAI DALL-E, Anthropic, others
   - Provider abstracted behind interface

5. **Composability**
   - Themes can layer/combine
   - Image sets can be subset/filtered
   - Outputs organized for easy comparison

### Component Overview

```
themed-image-toolkit/
├── config/
│   ├── themes/                    # Theme definitions
│   │   ├── corporate-nordic.json
│   │   ├── miami-vice.json
│   │   ├── keith-haring.json
│   │   └── snes-pixel-art.json
│   └── providers/                 # Image generation provider configs
│       ├── vertex-ai.json
│       └── openai-dalle.json
│
├── specs/                         # Image set specifications
│   ├── workshop-slides.json
│   ├── marketing-assets.json
│   └── social-media-posts.json
│
├── output/                        # Generated images
│   ├── workshop-slides-corporate/
│   ├── workshop-slides-miami-vice/
│   └── workshop-slides-keith-haring/
│
├── src/
│   ├── theme_manager.py           # Theme loading, validation, composition
│   ├── spec_parser.py             # Image spec parsing, validation
│   ├── prompt_compiler.py         # Combines theme + spec → final prompt
│   ├── providers/
│   │   ├── base.py                # Abstract provider interface
│   │   ├── vertex_ai.py           # Google Vertex AI implementation
│   │   └── openai.py              # OpenAI DALL-E implementation
│   ├── generator.py               # Orchestrates generation workflow
│   └── utils/
│       ├── validators.py          # JSON schema validation
│       ├── file_ops.py            # File naming, organization
│       └── logging.py             # Progress tracking, error logging
│
├── tools/
│   ├── theme-create               # Interactive theme creation wizard
│   ├── spec-create                # Interactive spec creation wizard
│   ├── generate                   # Main generation command
│   ├── preview                    # Preview prompts without generating
│   └── compare                    # Compare outputs across themes
│
├── schemas/
│   ├── theme.schema.json          # JSON schema for themes
│   └── spec.schema.json           # JSON schema for image specs
│
├── tests/
│   ├── test_theme_manager.py
│   ├── test_spec_parser.py
│   ├── test_prompt_compiler.py
│   └── fixtures/
│       ├── themes/
│       └── specs/
│
├── docs/
│   ├── GETTING_STARTED.md
│   ├── THEME_GUIDE.md
│   ├── SPEC_GUIDE.md
│   └── API_REFERENCE.md
│
├── examples/
│   ├── 01-simple-theme/
│   ├── 02-layered-themes/
│   └── 03-batch-generation/
│
├── README.md
├── requirements.txt
└── setup.py
```

---

## File Formats & Schemas

### Theme Definition (JSON)

A theme defines the visual style applied to all images.

**Schema:** `schemas/theme.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["name", "version", "description", "style"],
  "properties": {
    "name": {
      "type": "string",
      "description": "Unique theme identifier",
      "pattern": "^[a-z0-9-]+$"
    },
    "version": {
      "type": "string",
      "description": "Semantic version (e.g., 1.0.0)"
    },
    "description": {
      "type": "string",
      "description": "Human-readable theme description"
    },
    "metadata": {
      "type": "object",
      "properties": {
        "author": {"type": "string"},
        "created": {"type": "string", "format": "date"},
        "tags": {"type": "array", "items": {"type": "string"}}
      }
    },
    "style": {
      "type": "object",
      "required": ["basePrompt"],
      "properties": {
        "basePrompt": {
          "type": "string",
          "description": "Core style instructions prepended to all prompts"
        },
        "aspectRatio": {
          "type": "string",
          "enum": ["1:1", "16:9", "9:16", "4:3", "3:4"],
          "default": "1:1"
        },
        "palette": {
          "type": "object",
          "description": "Color palette specification",
          "properties": {
            "primary": {"type": "array", "items": {"type": "string"}},
            "secondary": {"type": "array", "items": {"type": "string"}},
            "neutral": {"type": "array", "items": {"type": "string"}},
            "accent": {"type": "array", "items": {"type": "string"}}
          }
        },
        "typography": {
          "type": "object",
          "properties": {
            "instructions": {"type": "string"},
            "fontFamilies": {"type": "array", "items": {"type": "string"}}
          }
        },
        "composition": {
          "type": "object",
          "properties": {
            "layout": {"type": "string"},
            "spacing": {"type": "string"},
            "alignment": {"type": "string"}
          }
        },
        "mood": {
          "type": "string",
          "description": "Overall emotional tone"
        },
        "technicalInstructions": {
          "type": "object",
          "properties": {
            "lighting": {"type": "string"},
            "materials": {"type": "string"},
            "rendering": {"type": "string"},
            "doNot": {
              "type": "array",
              "items": {"type": "string"},
              "description": "Prohibitions (e.g., 'DO NOT render hex codes as text')"
            }
          }
        },
        "layers": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Optional: references to other themes to layer/compose"
        }
      }
    },
    "provider": {
      "type": "object",
      "description": "Provider-specific overrides",
      "properties": {
        "vertexAI": {
          "type": "object",
          "properties": {
            "model": {"type": "string", "default": "gemini-3-pro-image-preview"},
            "location": {"type": "string", "default": "global"},
            "safetySettings": {"type": "object"}
          }
        },
        "openAI": {
          "type": "object",
          "properties": {
            "model": {"type": "string", "default": "dall-e-3"},
            "quality": {"type": "string", "enum": ["standard", "hd"]},
            "style": {"type": "string", "enum": ["vivid", "natural"]}
          }
        }
      }
    }
  }
}
```

**Example:** `config/themes/corporate-nordic.json`

```json
{
  "name": "corporate-nordic",
  "version": "1.0.0",
  "description": "Nordic 'serious-but-playful' professional aesthetic for tax advisors and lawyers",
  "metadata": {
    "author": "Eivind Throndsen",
    "created": "2026-01-28",
    "tags": ["professional", "nordic", "minimalist", "playful"]
  },
  "style": {
    "basePrompt": "Nordic 'serious-but-playful' professional brand aesthetic for playful tax advisors and lawyers; Scandinavian minimalism with warm humanity; clean grid-based layout; lots of negative space; crisp typography; calm, trustworthy tone; 'credible first, fun second.'",
    "aspectRatio": "1:1",
    "palette": {
      "primary": ["warm terracotta brown", "soft sky blue"],
      "accent": ["fresh sage green"],
      "neutral": ["light grey", "white", "pale oak"]
    },
    "typography": {
      "instructions": "modern grotesk or geometric sans for headings; highly legible serif or sans for body; precise spacing; generous leading; numeric tables styled elegantly",
      "fontFamilies": ["Vend Sans", "geometric sans-serif"]
    },
    "composition": {
      "layout": "modular cards; clear hierarchy; strong alignment; subtle rounded corners",
      "spacing": "lots of negative space; generous margins",
      "alignment": "strong grid alignment"
    },
    "mood": "confident; precise; welcoming; slightly witty; modern Nordic; high trust; approachable expertise; tax and law made humane",
    "technicalInstructions": {
      "lighting": "bright overcast daylight; soft shadows; high clarity; no harsh contrast",
      "materials": "matte paper texture; frosted glass; pale oak; brushed steel; soft wool felt",
      "rendering": "clean editorial photography or soft flat illustration",
      "doNot": [
        "DO NOT render hex codes, color names, or labels as text in the image",
        "DO NOT include clutter or excessive details",
        "DO NOT use harsh lighting or dramatic shadows"
      ]
    }
  },
  "provider": {
    "vertexAI": {
      "model": "gemini-3-pro-image-preview",
      "location": "global"
    }
  }
}
```

**Example:** `config/themes/keith-haring.json`

```json
{
  "name": "keith-haring",
  "version": "1.0.0",
  "description": "Bold line art pop art style inspired by Keith Haring's street art aesthetic",
  "metadata": {
    "author": "Eivind Throndsen",
    "created": "2026-01-31",
    "tags": ["pop-art", "street-art", "bold", "energetic", "activism"]
  },
  "style": {
    "basePrompt": "Keith Haring style pop art: bold black outlines, radiant lines, energetic dancing figures, street art aesthetic, vibrant colors, and social activism themes with edgy undertones.",
    "aspectRatio": "1:1",
    "palette": {
      "primary": ["electric yellow", "hot pink", "bright orange"],
      "secondary": ["madder brown #7A2822", "columbia blue #ADDDFF", "kelly green #2FA944"],
      "neutral": ["black", "pure white"]
    },
    "typography": {
      "instructions": "Avoid text in images; if text needed, use bold graffiti-style lettering"
    },
    "composition": {
      "layout": "High energy, repetitive patterns, figures in motion, dynamic breakdance poses",
      "spacing": "Tight compositions, interconnected figures, radiant energy lines",
      "alignment": "Organic, flowing, street art spontaneity"
    },
    "mood": "Energetic, accessible, political, edgy, celebratory, activist, community-focused",
    "technicalInstructions": {
      "lighting": "Flat, bright, high-contrast street art lighting",
      "materials": "Subway wall aesthetic, spray paint, chalk on black, poster paint",
      "rendering": "Bold flat colors, thick consistent black outlines, no gradients, urban graffiti texture",
      "doNot": [
        "DO NOT include text labels or explanatory text",
        "DO NOT use realistic shading or 3D rendering",
        "DO NOT use subtle colors or pastels"
      ]
    }
  },
  "provider": {
    "vertexAI": {
      "model": "gemini-3-pro-image-preview",
      "location": "global"
    }
  }
}
```

---

### Image Specification (JSON)

An image specification defines the semantic content of images, independent of visual style.

**Schema:** `schemas/spec.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["name", "version", "images"],
  "properties": {
    "name": {
      "type": "string",
      "description": "Unique identifier for this image set"
    },
    "version": {
      "type": "string",
      "description": "Semantic version"
    },
    "description": {
      "type": "string",
      "description": "Human-readable description of this set"
    },
    "metadata": {
      "type": "object",
      "properties": {
        "author": {"type": "string"},
        "created": {"type": "string", "format": "date"},
        "project": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}}
      }
    },
    "defaults": {
      "type": "object",
      "description": "Default values applied to all images",
      "properties": {
        "theme": {"type": "string"},
        "aspectRatio": {"type": "string"},
        "provider": {"type": "string"}
      }
    },
    "images": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "required": ["id", "title", "prompt"],
        "properties": {
          "id": {
            "type": "string",
            "description": "Unique identifier within this set",
            "pattern": "^[a-z0-9-_]+$"
          },
          "title": {
            "type": "string",
            "description": "Human-readable title"
          },
          "prompt": {
            "type": "string",
            "description": "Semantic content description (theme-agnostic)"
          },
          "category": {
            "type": "string",
            "description": "Optional category for organization"
          },
          "tags": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Tags for filtering/grouping"
          },
          "metadata": {
            "type": "object",
            "description": "Arbitrary metadata"
          },
          "overrides": {
            "type": "object",
            "description": "Image-specific overrides",
            "properties": {
              "theme": {"type": "string"},
              "aspectRatio": {"type": "string"},
              "promptSuffix": {"type": "string"},
              "provider": {"type": "string"}
            }
          }
        }
      }
    }
  }
}
```

**Example:** `specs/workshop-slides.json`

```json
{
  "name": "ai-workshop-slides",
  "version": "1.0.0",
  "description": "Image prompts for AI Workshop presentation slides",
  "metadata": {
    "author": "Eivind Throndsen",
    "created": "2026-01-28",
    "project": "tax-legal-workshop-2026-01",
    "tags": ["workshop", "ai", "legal", "education"]
  },
  "defaults": {
    "theme": "corporate-nordic",
    "aspectRatio": "1:1",
    "provider": "vertex-ai"
  },
  "images": [
    {
      "id": "slide-01-unknown-territory",
      "title": "We're In Unknown Territory",
      "category": "intro-theory",
      "prompt": "Explorer figure holding compass, standing at edge of foggy landscape with unclear path ahead, sense of frontier and exploration, professional color palette",
      "tags": ["exploration", "uncertainty", "frontier"]
    },
    {
      "id": "slide-02-double-loop-learning",
      "title": "Double Loop Learning",
      "category": "intro-theory",
      "prompt": "Two concentric circles diagram, inner loop labeled 'tool use,' outer loop labeled 'workflow transformation,' arrows showing iteration and learning cycles",
      "tags": ["learning", "systems-thinking", "iteration"]
    },
    {
      "id": "slide-03-context-windows",
      "title": "Context Windows Explained",
      "category": "intro-theory",
      "prompt": "Visual representation of expanding containers representing different AI context window sizes, showing ChatGPT (smaller), ChatGPT Pro (medium), and Gemini Pro (largest) with capacity indicators, clean infographic style",
      "tags": ["technical", "comparison", "capacity"]
    },
    {
      "id": "slide-04-markdown-superiority",
      "title": "Why Markdown Beats Everything",
      "category": "intro-theory",
      "prompt": "Side-by-side comparison showing cluttered PDF/Word document on left versus clean, organized markdown text on right, with checkmark or approval symbol on markdown side, clear before-and-after visual",
      "tags": ["format", "comparison", "best-practice"]
    },
    {
      "id": "slide-05-grounding",
      "title": "Grounding Your Queries",
      "category": "intro-theory",
      "prompt": "Anchor icon connected to document icon with solid chain (representing grounding) versus floating balloon icon (representing ungrounded), clean metaphorical illustration showing stability vs uncertainty",
      "tags": ["grounding", "verification", "accuracy"]
    },
    {
      "id": "slide-06-probabilistic-vs-deterministic",
      "title": "Probabilistic vs Deterministic",
      "category": "intro-theory",
      "prompt": "Split brain illustration - left side showing binary code and logic gates (deterministic thinking), right side showing probability clouds and neural networks (probabilistic AI), contrasting visual metaphor",
      "tags": ["technical", "ai-fundamentals", "comparison"]
    },
    {
      "id": "slide-07-trust-but-verify",
      "title": "Trust, But Verify",
      "category": "intro-theory",
      "prompt": "Human and AI robot shaking hands with magnifying glass positioned between them, symbolizing partnership combined with verification, professional collaborative illustration",
      "tags": ["trust", "verification", "collaboration"]
    },
    {
      "id": "slide-08-model-selection",
      "title": "Choosing the Right Model",
      "category": "tips-tricks",
      "prompt": "Three-path fork in road, each path labeled Fast, Pro, and Thinking, with visual characteristics showing speed vs depth trade-offs, decision-making visual metaphor",
      "tags": ["models", "decision-making", "strategy"]
    },
    {
      "id": "slide-09-thinking-mode",
      "title": "When to Use Thinking Mode",
      "category": "tips-tricks",
      "prompt": "AI 'thinking' visualization with connected thought bubbles showing reasoning chain from question through analysis steps to conclusion, thoughtful and analytical aesthetic",
      "tags": ["thinking-mode", "reasoning", "analysis"]
    },
    {
      "id": "slide-10-metaprompting",
      "title": "Metaprompting for Pro Mode",
      "category": "tips-tricks",
      "prompt": "Conversation flow diagram showing user asking for prompt help, AI responding with clarifying questions, iteratively building refined prompt, showing collaborative refinement process",
      "tags": ["metaprompting", "technique", "iteration"]
    }
  ]
}
```

---

### Generation Configuration (JSON)

Defines a specific generation job: which specs, which themes, which images.

**Schema:** `schemas/generation.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["spec", "themes", "output"],
  "properties": {
    "spec": {
      "type": "string",
      "description": "Path to image specification JSON file"
    },
    "themes": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Theme names or paths to apply"
    },
    "output": {
      "type": "object",
      "required": ["directory"],
      "properties": {
        "directory": {"type": "string"},
        "format": {
          "type": "string",
          "enum": ["png", "jpg", "webp"],
          "default": "png"
        },
        "namingPattern": {
          "type": "string",
          "description": "Pattern: {id}, {title}, {theme}, {category}, {index}",
          "default": "{theme}_{id}"
        }
      }
    },
    "filter": {
      "type": "object",
      "description": "Filter which images to generate",
      "properties": {
        "ids": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Specific image IDs to generate"
        },
        "categories": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Generate only images in these categories"
        },
        "tags": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Generate only images with these tags"
        },
        "range": {
          "type": "object",
          "properties": {
            "start": {"type": "integer"},
            "end": {"type": "integer"}
          }
        }
      }
    },
    "provider": {
      "type": "object",
      "properties": {
        "name": {"type": "string", "enum": ["vertex-ai", "openai"]},
        "projectId": {"type": "string"},
        "apiKey": {"type": "string"},
        "rateLimit": {
          "type": "object",
          "properties": {
            "requestsPerMinute": {"type": "integer"},
            "delayBetweenRequests": {"type": "number"}
          }
        }
      }
    },
    "options": {
      "type": "object",
      "properties": {
        "dryRun": {
          "type": "boolean",
          "description": "Preview prompts without generating",
          "default": false
        },
        "skipExisting": {
          "type": "boolean",
          "description": "Skip images that already exist",
          "default": false
        },
        "retryFailed": {
          "type": "integer",
          "description": "Number of retry attempts for failed generations",
          "default": 2
        },
        "parallel": {
          "type": "boolean",
          "description": "Generate images in parallel (where supported)",
          "default": false
        }
      }
    }
  }
}
```

**Example:** `config/generation-jobs/workshop-multi-theme.json`

```json
{
  "spec": "specs/workshop-slides.json",
  "themes": [
    "corporate-nordic",
    "keith-haring",
    "miami-vice"
  ],
  "output": {
    "directory": "output/workshop-comparison",
    "format": "png",
    "namingPattern": "{theme}/{id}_{title}"
  },
  "filter": {
    "ids": [
      "slide-01-unknown-territory",
      "slide-02-double-loop-learning",
      "slide-03-context-windows",
      "slide-04-markdown-superiority",
      "slide-05-grounding"
    ]
  },
  "provider": {
    "name": "vertex-ai",
    "projectId": "my-gcp-project",
    "rateLimit": {
      "requestsPerMinute": 60,
      "delayBetweenRequests": 1.5
    }
  },
  "options": {
    "dryRun": false,
    "skipExisting": true,
    "retryFailed": 3,
    "parallel": false
  }
}
```

---

## Core Components

### 1. Theme Manager (`src/theme_manager.py`)

**Responsibilities:**
- Load theme JSON files
- Validate against schema
- Resolve theme layers/composition
- Provide compiled theme instructions

**Key Methods:**

```python
class ThemeManager:
    def load_theme(self, theme_path: str) -> Theme:
        """Load and validate theme from JSON file."""

    def get_compiled_prompt(self, theme: Theme) -> str:
        """Compile theme into final prompt prefix."""

    def compose_themes(self, base_theme: Theme, layers: List[Theme]) -> Theme:
        """Layer multiple themes (optional advanced feature)."""

    def list_themes(self, directory: str) -> List[str]:
        """List all available themes in directory."""

    def validate_theme(self, theme: dict) -> bool:
        """Validate theme against JSON schema."""
```

**Example Usage:**

```python
from theme_manager import ThemeManager

tm = ThemeManager()
theme = tm.load_theme("config/themes/corporate-nordic.json")
prompt_prefix = tm.get_compiled_prompt(theme)

print(prompt_prefix)
# Output: "Nordic 'serious-but-playful' professional brand aesthetic..."
```

---

### 2. Spec Parser (`src/spec_parser.py`)

**Responsibilities:**
- Load image specification JSON
- Validate against schema
- Filter images by category/tag/ID
- Apply defaults and overrides

**Key Methods:**

```python
class SpecParser:
    def load_spec(self, spec_path: str) -> ImageSpec:
        """Load and validate image specification."""

    def get_images(self, spec: ImageSpec, filters: dict = None) -> List[ImageItem]:
        """Get filtered list of images to generate."""

    def apply_defaults(self, spec: ImageSpec) -> ImageSpec:
        """Apply default values to all images."""

    def validate_spec(self, spec: dict) -> bool:
        """Validate spec against JSON schema."""
```

**Example Usage:**

```python
from spec_parser import SpecParser

sp = SpecParser()
spec = sp.load_spec("specs/workshop-slides.json")
images = sp.get_images(spec, filters={"category": "intro-theory"})

for img in images:
    print(f"{img.id}: {img.title}")
```

---

### 3. Prompt Compiler (`src/prompt_compiler.py`)

**Responsibilities:**
- Combine theme + image spec → final prompt
- Handle aspect ratio, palette injection
- Apply technical instructions
- Ensure "DO NOT" instructions are included

**Key Methods:**

```python
class PromptCompiler:
    def compile_prompt(self, theme: Theme, image: ImageItem) -> str:
        """Compile final prompt from theme and image spec."""

    def inject_palette(self, prompt: str, palette: dict) -> str:
        """Inject color palette into prompt."""

    def apply_technical_instructions(self, prompt: str, instructions: dict) -> str:
        """Apply technical rendering instructions."""

    def get_aspect_ratio(self, theme: Theme, image: ImageItem) -> str:
        """Determine final aspect ratio (with overrides)."""
```

**Example Usage:**

```python
from prompt_compiler import PromptCompiler

pc = PromptCompiler()
final_prompt = pc.compile_prompt(theme, image)

print(final_prompt)
# Output:
# "Nordic 'serious-but-playful' professional brand aesthetic...
#  Explorer figure holding compass, standing at edge of foggy landscape...
#  Color palette: warm terracotta brown, soft sky blue...
#  DO NOT render hex codes as text..."
```

---

### 4. Provider Interface (`src/providers/base.py`)

**Responsibilities:**
- Abstract interface for image generation providers
- Handle API calls, authentication, rate limiting
- Return generated image data

**Key Methods:**

```python
from abc import ABC, abstractmethod

class ImageProvider(ABC):
    @abstractmethod
    def generate_image(self, prompt: str, config: dict) -> bytes:
        """Generate image from prompt, return image bytes."""

    @abstractmethod
    def validate_config(self, config: dict) -> bool:
        """Validate provider-specific configuration."""

    @abstractmethod
    def estimate_cost(self, num_images: int) -> float:
        """Estimate cost for generating N images."""
```

**Vertex AI Implementation:** `src/providers/vertex_ai.py`

```python
from google import genai
from google.genai import types
from .base import ImageProvider

class VertexAIProvider(ImageProvider):
    def __init__(self, project_id: str, location: str = "global"):
        self.client = genai.Client(
            vertexai=True,
            project=project_id,
            location=location
        )

    def generate_image(self, prompt: str, config: dict) -> bytes:
        """Generate using Gemini 3 Pro Image."""
        model = config.get("model", "gemini-3-pro-image-preview")
        response = self.client.models.generate_content(
            model=model,
            contents=prompt
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data:
                return part.inline_data.data

        raise Exception("No image data returned")

    def validate_config(self, config: dict) -> bool:
        """Validate Vertex AI config."""
        required = ["projectId"]
        return all(k in config for k in required)

    def estimate_cost(self, num_images: int) -> float:
        """Estimate cost (Gemini 3 Pro Image pricing)."""
        # Example: $0.04 per image
        return num_images * 0.04
```

---

### 5. Generator (`src/generator.py`)

**Responsibilities:**
- Orchestrate complete generation workflow
- Load theme, spec, apply filters
- Compile prompts
- Call provider
- Save images with proper naming
- Handle errors, retries, rate limiting
- Log progress

**Key Methods:**

```python
class Generator:
    def __init__(self, config: dict):
        self.theme_manager = ThemeManager()
        self.spec_parser = SpecParser()
        self.prompt_compiler = PromptCompiler()
        self.config = config

    def run(self) -> GenerationReport:
        """Execute complete generation job."""

    def generate_single(self, theme: Theme, image: ImageItem, provider: ImageProvider) -> str:
        """Generate single image, return output path."""

    def handle_retry(self, image: ImageItem, attempts: int) -> bool:
        """Retry failed generation with exponential backoff."""

    def create_report(self, results: List[dict]) -> GenerationReport:
        """Create summary report of generation job."""
```

**Example Usage:**

```python
from generator import Generator

config = {
    "spec": "specs/workshop-slides.json",
    "themes": ["corporate-nordic", "keith-haring"],
    "output": {"directory": "output/test"},
    "provider": {"name": "vertex-ai", "projectId": "my-project"}
}

gen = Generator(config)
report = gen.run()

print(f"Generated: {report.successful}/{report.total}")
print(f"Failed: {report.failed}")
print(f"Total cost: ${report.estimated_cost:.2f}")
```

---

## Tool Specifications

### 1. `theme-create` - Interactive Theme Creation

**Purpose:** Guide user through creating a new theme definition.

**Usage:**
```bash
theme-create --output config/themes/my-theme.json
```

**Interactive Prompts:**
1. Theme name (kebab-case)
2. Description
3. Base style prompt
4. Aspect ratio
5. Color palette (interactive color picker)
6. Typography instructions
7. Mood/tone
8. Technical instructions
9. Provider-specific settings

**Output:** Valid theme JSON file

**Features:**
- Validates input as you go
- Provides examples for each field
- Allows importing/extending existing theme as starting point
- Supports palette extraction from reference image

---

### 2. `spec-create` - Interactive Spec Creation

**Purpose:** Guide user through creating image specifications.

**Usage:**
```bash
spec-create --output specs/my-images.json
```

**Interactive Prompts:**
1. Spec name
2. Description
3. Default theme
4. Add images (loop):
   - ID
   - Title
   - Semantic prompt
   - Category
   - Tags

**Output:** Valid spec JSON file

**Features:**
- Validates IDs for uniqueness
- Suggests categories based on existing entries
- Allows bulk import from CSV/markdown
- Preview mode shows how prompts will look

---

### 3. `generate` - Main Generation Command

**Purpose:** Generate images from specs using themes.

**Usage:**

```bash
# Generate all images with single theme
generate --spec specs/workshop-slides.json \
         --theme corporate-nordic \
         --output output/workshop-nordic

# Generate with multiple themes
generate --spec specs/workshop-slides.json \
         --themes corporate-nordic,keith-haring,miami-vice \
         --output output/workshop-comparison

# Generate specific images only
generate --spec specs/workshop-slides.json \
         --theme corporate-nordic \
         --ids slide-01,slide-02,slide-03 \
         --output output/test

# Generate with category filter
generate --spec specs/workshop-slides.json \
         --theme corporate-nordic \
         --category intro-theory \
         --output output/intro-only

# Dry run (preview prompts without generating)
generate --spec specs/workshop-slides.json \
         --theme corporate-nordic \
         --dry-run

# Use generation config file
generate --config config/generation-jobs/workshop-multi-theme.json
```

**Options:**
- `--spec PATH`: Path to image specification JSON
- `--theme NAME`: Theme name or path (single)
- `--themes LIST`: Comma-separated theme list (multiple)
- `--output DIR`: Output directory
- `--ids LIST`: Comma-separated image IDs to generate
- `--category NAME`: Filter by category
- `--tags LIST`: Filter by tags
- `--range START-END`: Generate images in index range
- `--dry-run`: Preview prompts without generating
- `--skip-existing`: Skip images that already exist
- `--retry N`: Number of retry attempts for failures
- `--parallel`: Enable parallel generation (if supported)
- `--config PATH`: Load configuration from JSON file
- `--provider NAME`: Override provider (vertex-ai, openai)

**Output:**
- Generated images in specified directory
- Generation report (JSON)
- Log file with detailed progress

---

### 4. `preview` - Preview Prompts

**Purpose:** Preview final compiled prompts without generating images.

**Usage:**

```bash
# Preview all prompts
preview --spec specs/workshop-slides.json \
        --theme corporate-nordic

# Preview specific image
preview --spec specs/workshop-slides.json \
        --theme corporate-nordic \
        --id slide-01-unknown-territory

# Preview with multiple themes side-by-side
preview --spec specs/workshop-slides.json \
        --themes corporate-nordic,keith-haring \
        --id slide-01-unknown-territory \
        --compare

# Export prompts to file
preview --spec specs/workshop-slides.json \
        --theme corporate-nordic \
        --export prompts.txt
```

**Output:**
- Formatted display of final prompts
- Character/token counts
- Comparison view (when using --compare)
- Export to text/JSON

---

### 5. `compare` - Compare Generated Images

**Purpose:** View generated images side-by-side across themes.

**Usage:**

```bash
# Compare specific image across all themes in directory
compare --image-id slide-01-unknown-territory \
        --output-dir output/workshop-comparison

# Generate HTML comparison gallery
compare --spec specs/workshop-slides.json \
        --output-dir output/workshop-comparison \
        --format html \
        --output comparison.html

# Interactive terminal viewer
compare --spec specs/workshop-slides.json \
        --output-dir output/workshop-comparison \
        --interactive
```

**Output:**
- Side-by-side image comparison
- HTML gallery with metadata
- Interactive terminal viewer
- Export comparison grid

---

## Workflow

### End-to-End Workflow Example

**Scenario:** Generate workshop presentation images in multiple visual styles.

#### Phase 1: Define Themes

```bash
# Create Nordic corporate theme
theme-create --output config/themes/corporate-nordic.json
# Follow interactive prompts...

# Create Keith Haring theme
theme-create --output config/themes/keith-haring.json
# Follow interactive prompts...

# Create Miami Vice theme
theme-create --output config/themes/miami-vice.json
# Follow interactive prompts...
```

**Alternative:** Manually create JSON files or copy/modify existing themes.

#### Phase 2: Create Image Specifications

```bash
# Create workshop slides spec
spec-create --output specs/workshop-slides.json
# Follow interactive prompts to add 10 images...
```

**Alternative:** Manually create JSON file with image specifications.

#### Phase 3: Test with Small Batch

```bash
# Generate first 3 slides with Nordic theme
generate --spec specs/workshop-slides.json \
         --theme corporate-nordic \
         --ids slide-01,slide-02,slide-03 \
         --output output/test-nordic

# Review generated images
ls output/test-nordic/
```

#### Phase 4: Full Generation with Multiple Themes

```bash
# Generate all slides with 3 themes
generate --spec specs/workshop-slides.json \
         --themes corporate-nordic,keith-haring,miami-vice \
         --output output/workshop-full
```

**Output Structure:**
```
output/workshop-full/
├── corporate-nordic/
│   ├── slide-01-unknown-territory.png
│   ├── slide-02-double-loop-learning.png
│   └── ...
├── keith-haring/
│   ├── slide-01-unknown-territory.png
│   ├── slide-02-double-loop-learning.png
│   └── ...
├── miami-vice/
│   ├── slide-01-unknown-territory.png
│   ├── slide-02-double-loop-learning.png
│   └── ...
└── generation-report.json
```

#### Phase 5: Compare Results

```bash
# Generate HTML comparison gallery
compare --spec specs/workshop-slides.json \
        --output-dir output/workshop-full \
        --format html \
        --output comparison.html

# Open in browser
open comparison.html
```

#### Phase 6: Regenerate Specific Images

```bash
# Regenerate slide 5 in Keith Haring style (if unsatisfied)
generate --spec specs/workshop-slides.json \
         --theme keith-haring \
         --id slide-05-grounding \
         --output output/workshop-full/keith-haring
```

---

## Implementation Roadmap

### Phase 1: Core Foundation (Week 1)

**Deliverables:**
1. Project structure setup
2. JSON schemas (theme, spec, generation)
3. Schema validators
4. ThemeManager (load, validate, compile)
5. SpecParser (load, validate, filter)
6. PromptCompiler (basic compilation)
7. Unit tests for core components

**Success Criteria:**
- Can load and validate theme JSON
- Can load and validate spec JSON
- Can compile prompt from theme + spec

---

### Phase 2: Provider Integration (Week 1-2)

**Deliverables:**
1. Provider interface (base.py)
2. Vertex AI provider implementation
3. Authentication handling (GCP)
4. Rate limiting
5. Error handling and retries
6. Unit tests with mocked API calls

**Success Criteria:**
- Can generate single image via Vertex AI
- Handles rate limits gracefully
- Retries failed requests

---

### Phase 3: CLI Tools (Week 2)

**Deliverables:**
1. `generate` command (basic)
2. `preview` command
3. File naming logic
4. Output organization
5. Progress logging
6. Generation reports

**Success Criteria:**
- Can generate batch of images
- Can preview prompts
- Proper file organization

---

### Phase 4: Interactive Tools (Week 2-3)

**Deliverables:**
1. `theme-create` wizard
2. `spec-create` wizard
3. Input validation
4. Example/template support

**Success Criteria:**
- Non-technical user can create theme
- Non-technical user can create spec

---

### Phase 5: Comparison & Refinement (Week 3)

**Deliverables:**
1. `compare` command
2. HTML gallery generator
3. Interactive terminal viewer
4. Regeneration workflow

**Success Criteria:**
- Can view images side-by-side
- Can generate comparison gallery
- Easy to identify and regenerate failed images

---

### Phase 6: Advanced Features (Week 4+)

**Deliverables:**
1. Theme layering/composition
2. OpenAI DALL-E provider
3. Parallel generation
4. Cost estimation
5. Palette extraction from reference images
6. Bulk import (CSV → spec)

**Success Criteria:**
- Can combine multiple themes
- Supports multiple providers
- Accurate cost estimation

---

## Usage Examples

### Example 1: Marketing Asset Variants

**Scenario:** Generate social media images in 3 brand styles.

**1. Create spec:**

`specs/social-media-posts.json`
```json
{
  "name": "social-posts-q1-2026",
  "version": "1.0.0",
  "description": "Social media posts for Q1 2026 campaign",
  "images": [
    {
      "id": "post-01-product-launch",
      "title": "Product Launch Announcement",
      "prompt": "Smartphone with glowing screen displaying app interface, floating in space with abstract tech elements, modern and sleek, celebration vibe",
      "tags": ["product", "launch", "tech"]
    },
    {
      "id": "post-02-customer-testimonial",
      "title": "Customer Testimonial",
      "prompt": "Happy customer holding phone with five-star rating visible, warm friendly setting, authentic and relatable mood",
      "tags": ["testimonial", "social-proof"]
    }
  ]
}
```

**2. Generate with 3 themes:**

```bash
generate --spec specs/social-media-posts.json \
         --themes brand-primary,brand-playful,brand-minimal \
         --output output/social-q1 \
         --provider vertex-ai
```

**3. Compare results:**

```bash
compare --spec specs/social-media-posts.json \
        --output-dir output/social-q1 \
        --format html \
        --output social-comparison.html
```

**4. Select best variants and deploy.**

---

### Example 2: Educational Content

**Scenario:** Generate diagram images for online course with consistent visual style.

**1. Create theme:**

`config/themes/educational-diagrams.json`
```json
{
  "name": "educational-diagrams",
  "version": "1.0.0",
  "description": "Clean, accessible educational diagram style",
  "style": {
    "basePrompt": "Clean educational diagram style: simple shapes, clear labels, high contrast, accessible color palette (colorblind-safe), minimal clutter, textbook quality",
    "aspectRatio": "16:9",
    "palette": {
      "primary": ["deep blue", "warm orange"],
      "neutral": ["light grey", "white", "dark charcoal"]
    },
    "mood": "clear, educational, accessible, professional",
    "technicalInstructions": {
      "doNot": [
        "DO NOT use decorative elements",
        "DO NOT use low-contrast colors",
        "DO NOT include unnecessary details"
      ]
    }
  }
}
```

**2. Create spec with 50 diagram prompts:**

`specs/course-diagrams.json`
```json
{
  "name": "python-basics-diagrams",
  "description": "Diagrams for Python Basics online course",
  "images": [
    {
      "id": "diagram-01-variables",
      "title": "Variables and Memory",
      "prompt": "Diagram showing variable names pointing to values in computer memory, boxes representing memory locations, arrows showing assignment"
    },
    {
      "id": "diagram-02-functions",
      "title": "Function Input-Output",
      "prompt": "Flowchart showing function with input parameters going in, processing box in middle, output value coming out"
    }
    // ... 48 more
  ]
}
```

**3. Generate all diagrams:**

```bash
generate --spec specs/course-diagrams.json \
         --theme educational-diagrams \
         --output output/course-diagrams
```

**4. Regenerate specific diagrams if needed:**

```bash
# Preview first to check prompt
preview --spec specs/course-diagrams.json \
        --theme educational-diagrams \
        --id diagram-15-loops

# Regenerate if prompt needs adjustment
generate --spec specs/course-diagrams.json \
         --theme educational-diagrams \
         --id diagram-15-loops \
         --output output/course-diagrams
```

---

### Example 3: A/B Testing Visual Styles

**Scenario:** Test which visual style performs better for landing page.

**1. Create 2 theme variants:**

- `themes/landing-energetic.json` (bright, bold colors)
- `themes/landing-calm.json` (muted, professional)

**2. Create spec with hero image variants:**

```json
{
  "name": "landing-hero-test",
  "images": [
    {
      "id": "hero-01",
      "prompt": "Professional team collaborating around laptop, modern office, diverse group, productive energy"
    }
  ]
}
```

**3. Generate both variants:**

```bash
generate --spec specs/landing-hero-test.json \
         --themes landing-energetic,landing-calm \
         --output output/ab-test
```

**4. Deploy to A/B testing platform, measure conversion rates.**

---

## Testing Strategy

### Unit Tests

**Coverage:**
- ThemeManager: load, validate, compile
- SpecParser: load, validate, filter
- PromptCompiler: compilation logic
- Validators: JSON schema validation

**Framework:** pytest

**Example:**

```python
# tests/test_theme_manager.py
import pytest
from src.theme_manager import ThemeManager

def test_load_valid_theme():
    tm = ThemeManager()
    theme = tm.load_theme("tests/fixtures/themes/valid-theme.json")
    assert theme.name == "test-theme"
    assert theme.version == "1.0.0"

def test_load_invalid_theme():
    tm = ThemeManager()
    with pytest.raises(ValidationError):
        tm.load_theme("tests/fixtures/themes/invalid-theme.json")

def test_compile_prompt():
    tm = ThemeManager()
    theme = tm.load_theme("tests/fixtures/themes/minimal-theme.json")
    prompt = tm.get_compiled_prompt(theme)
    assert "aspect ratio: 1:1" in prompt.lower()
    assert "do not" in prompt.lower()
```

---

### Integration Tests

**Coverage:**
- Full workflow: spec → theme → compiled prompt
- Provider interactions (mocked)
- File I/O
- CLI commands

**Example:**

```python
# tests/test_integration.py
def test_full_generation_workflow(tmp_path):
    """Test complete workflow from spec to generated image."""
    # Setup
    spec_path = "tests/fixtures/specs/simple-spec.json"
    theme_path = "tests/fixtures/themes/simple-theme.json"
    output_dir = tmp_path / "output"

    # Mock provider
    with mock.patch('src.providers.vertex_ai.VertexAIProvider') as MockProvider:
        MockProvider.return_value.generate_image.return_value = b"fake_image_data"

        # Run generation
        config = {
            "spec": spec_path,
            "themes": [theme_path],
            "output": {"directory": str(output_dir)}
        }
        gen = Generator(config)
        report = gen.run()

        # Verify
        assert report.successful == 1
        assert (output_dir / "simple-theme" / "test-image.png").exists()
```

---

### End-to-End Tests

**Coverage:**
- Real API calls (separate test project)
- CLI tool invocations
- File creation and organization

**Example:**

```bash
# tests/e2e/test_basic_workflow.sh
#!/bin/bash

# Create test spec
spec-create --non-interactive \
            --name test-spec \
            --output /tmp/test-spec.json \
            --image "test-01:Test Image:Simple test prompt"

# Generate with test theme
generate --spec /tmp/test-spec.json \
         --theme test-theme \
         --output /tmp/test-output

# Verify output exists
test -f /tmp/test-output/test-theme/test-01.png || exit 1

echo "E2E test passed"
```

---

## Future Enhancements

### Version 2.0 Features

**1. Advanced Theme Composition**

Allow themes to extend/layer:

```json
{
  "name": "corporate-nordic-dark",
  "extends": "corporate-nordic",
  "overrides": {
    "palette": {
      "neutral": ["dark charcoal", "black", "deep grey"]
    },
    "mood": "serious, dramatic, high-contrast"
  }
}
```

**2. Conditional Prompt Logic**

Support conditional variations within single spec:

```json
{
  "id": "hero-image",
  "prompt": "Professional team collaborating",
  "variations": [
    {
      "condition": "theme.style.mood contains 'energetic'",
      "promptSuffix": "dynamic poses, bright energy, movement"
    },
    {
      "condition": "theme.style.mood contains 'calm'",
      "promptSuffix": "relaxed poses, peaceful atmosphere, stability"
    }
  ]
}
```

**3. Palette Extraction Tool**

Extract color palette from reference image:

```bash
palette-extract --image reference.jpg \
                --output config/palettes/extracted-palette.json

# Use in theme
theme-create --palette config/palettes/extracted-palette.json
```

**4. Multi-Model Ensemble**

Generate same image with multiple providers, select best:

```bash
generate --spec specs/important-hero.json \
         --theme corporate \
         --providers vertex-ai,openai,anthropic \
         --select-best
```

**5. Prompt Optimization**

Learn from user selections to improve prompts:

```bash
# User selects preferred outputs
select-best --output-dir output/workshop-full \
            --selections selections.json

# Train optimizer
optimize-prompts --spec specs/workshop-slides.json \
                 --selections selections.json \
                 --output specs/workshop-slides-v2.json
```

**6. Animation Support**

Generate image sequences for animations:

```json
{
  "id": "loading-animation",
  "type": "sequence",
  "frames": 12,
  "prompt": "Loading spinner with brand colors, frame {frame_number} of {total_frames}"
}
```

**7. Web UI**

Visual interface for theme creation, spec editing, comparison:

```bash
theme-toolkit serve --port 3000
# Opens browser to localhost:3000
```

**8. Template Library**

Curated library of themes and specs:

```bash
# Browse templates
theme-toolkit templates list

# Install template
theme-toolkit templates install keith-haring

# Use template
generate --spec specs/my-images.json \
         --theme keith-haring \
         --output output/
```

**9. Cost Optimization**

Analyze and optimize generation costs:

```bash
# Estimate cost before generating
estimate-cost --spec specs/workshop-slides.json \
              --themes corporate,keith-haring,miami-vice

# Generate with budget limit
generate --spec specs/workshop-slides.json \
         --themes corporate,keith-haring,miami-vice \
         --budget 50.00 \
         --prioritize category:intro-theory
```

**10. Collaborative Workflows**

Team features:

- Shared theme library
- Spec version control integration
- Review/approval workflow
- Comments on generated images

---

## Appendix A: Complete File Examples

### Complete Theme Example

`config/themes/miami-vice.json`

```json
{
  "name": "miami-vice",
  "version": "1.0.0",
  "description": "1980s Miami Vice aesthetic with neon colors and retro vibes",
  "metadata": {
    "author": "Eivind Throndsen",
    "created": "2026-01-30",
    "tags": ["retro", "1980s", "neon", "miami", "bold"]
  },
  "style": {
    "basePrompt": "1980s Miami Vice aesthetic: bold neon colors, palm trees, art deco elements, retro-futuristic vibe, sunset gradients, chrome accents, geometric shapes, nostalgic 80s energy",
    "aspectRatio": "16:9",
    "palette": {
      "primary": ["neon pink", "electric cyan"],
      "secondary": ["sunset coral", "palm green"],
      "neutral": ["black", "white", "chrome silver"],
      "accent": ["electric purple", "hot magenta", "laser blue"]
    },
    "typography": {
      "instructions": "Bold geometric sans-serif fonts, art deco lettering, chrome text effects, neon glow on text",
      "fontFamilies": ["Eurostile", "ITC Avant Garde", "geometric display fonts"]
    },
    "composition": {
      "layout": "Dramatic diagonal compositions, symmetrical art deco patterns, grid overlays, VHS scan lines",
      "spacing": "Bold use of negative space, dramatic contrast, layered geometric shapes",
      "alignment": "Centered compositions, symmetrical balance, strong vertical/horizontal axes"
    },
    "mood": "nostalgic, energetic, bold, glamorous, retro-futuristic, sun-soaked, neon-lit nights, 1980s optimism",
    "technicalInstructions": {
      "lighting": "Sunset gradient lighting (pink to purple to cyan), neon glow effects, rim lighting, dramatic backlighting, high contrast",
      "materials": "Chrome, neon tubes, palm fronds, pink stucco, turquoise water, white sand, art deco glass, pastel surfaces",
      "rendering": "Soft focus with sharp neon highlights, retro film grain, VHS aesthetic, slight chromatic aberration, vibrant saturation",
      "doNot": [
        "DO NOT use muted or desaturated colors",
        "DO NOT include modern technology (smartphones, laptops)",
        "DO NOT use realistic lighting (must be stylized 80s)",
        "DO NOT render color codes as visible text"
      ]
    }
  },
  "provider": {
    "vertexAI": {
      "model": "gemini-3-pro-image-preview",
      "location": "global",
      "safetySettings": {
        "harassment": "BLOCK_ONLY_HIGH",
        "hate_speech": "BLOCK_ONLY_HIGH",
        "sexually_explicit": "BLOCK_ONLY_HIGH",
        "dangerous_content": "BLOCK_ONLY_HIGH"
      }
    },
    "openAI": {
      "model": "dall-e-3",
      "quality": "hd",
      "style": "vivid"
    }
  }
}
```

---

### Complete Spec Example

`specs/product-launch.json`

```json
{
  "name": "product-launch-campaign",
  "version": "1.0.0",
  "description": "Visual assets for Q2 2026 product launch campaign",
  "metadata": {
    "author": "Marketing Team",
    "created": "2026-02-01",
    "project": "product-x-launch",
    "tags": ["marketing", "product-launch", "social-media"]
  },
  "defaults": {
    "theme": "brand-primary",
    "aspectRatio": "1:1",
    "provider": "vertex-ai"
  },
  "images": [
    {
      "id": "hero-main",
      "title": "Main Hero Image",
      "category": "hero",
      "prompt": "Product X smartphone floating in space surrounded by abstract tech elements, glowing screen showing app interface, premium and futuristic vibe, celebration energy",
      "tags": ["product", "hero", "premium"],
      "metadata": {
        "usage": "Website hero, email header",
        "priority": "high"
      }
    },
    {
      "id": "hero-lifestyle",
      "title": "Lifestyle Hero",
      "category": "hero",
      "prompt": "Young professional using Product X in modern coffee shop, natural window light, authentic moment, aspirational but relatable",
      "tags": ["lifestyle", "hero", "authentic"],
      "overrides": {
        "aspectRatio": "16:9"
      }
    },
    {
      "id": "feature-01-camera",
      "title": "Camera Feature",
      "category": "features",
      "prompt": "Close-up of Product X camera lenses with light rays, technical precision, premium materials visible, focus on camera excellence",
      "tags": ["features", "camera", "technical"]
    },
    {
      "id": "feature-02-battery",
      "title": "Battery Life Feature",
      "category": "features",
      "prompt": "Product X displaying battery indicator showing 100%, glowing energy visualization, all-day power concept",
      "tags": ["features", "battery", "performance"]
    },
    {
      "id": "social-01-announcement",
      "title": "Launch Announcement (Square)",
      "category": "social",
      "prompt": "Product X emerging from light burst, 'Now Available' energy, excitement and celebration, bold and eye-catching",
      "tags": ["social", "announcement", "square"],
      "overrides": {
        "aspectRatio": "1:1"
      }
    },
    {
      "id": "social-02-story",
      "title": "Instagram Story",
      "category": "social",
      "prompt": "Vertical composition showing Product X in hand, swiping through colorful app screens, dynamic and engaging",
      "tags": ["social", "story", "vertical"],
      "overrides": {
        "aspectRatio": "9:16"
      }
    },
    {
      "id": "email-header",
      "title": "Email Campaign Header",
      "category": "email",
      "prompt": "Wide banner showing Product X with key features highlighted (camera, battery, screen), clean and informative layout",
      "tags": ["email", "banner", "informative"],
      "overrides": {
        "aspectRatio": "16:9"
      }
    },
    {
      "id": "comparison-before",
      "title": "Before (Old Product)",
      "category": "comparison",
      "prompt": "Older smartphone model looking dated, muted colors, showing limitations, slightly worn",
      "tags": ["comparison", "before"]
    },
    {
      "id": "comparison-after",
      "title": "After (Product X)",
      "category": "comparison",
      "prompt": "Product X looking premium and modern, vibrant colors, showing advanced features, sleek and new",
      "tags": ["comparison", "after"]
    },
    {
      "id": "testimonial-background",
      "title": "Testimonial Background",
      "category": "testimonial",
      "prompt": "Abstract gradient background with subtle tech elements, space for text overlay, premium and modern feel",
      "tags": ["testimonial", "background", "abstract"]
    }
  ]
}
```

---

## Appendix B: CLI Reference

### Complete Command Reference

```bash
# theme-create
theme-create [OPTIONS]
  --output PATH              Output JSON file path (required)
  --template NAME            Start from template theme
  --extend PATH              Extend existing theme
  --palette-from-image PATH  Extract palette from image
  --non-interactive          Use defaults, no prompts

# spec-create
spec-create [OPTIONS]
  --output PATH              Output JSON file path (required)
  --template NAME            Start from template spec
  --import-csv PATH          Import from CSV file
  --import-markdown PATH     Import from markdown file
  --non-interactive          Use defaults, no prompts

# generate
generate [OPTIONS]
  --spec PATH                Image specification JSON (required)
  --theme NAME               Single theme name/path
  --themes LIST              Comma-separated theme list
  --output DIR               Output directory (required)
  --ids LIST                 Comma-separated image IDs
  --category NAME            Filter by category
  --tags LIST                Comma-separated tags
  --range START-END          Index range (e.g., 1-10)
  --dry-run                  Preview only, don't generate
  --skip-existing            Skip existing files
  --retry N                  Retry attempts (default: 2)
  --parallel                 Enable parallel generation
  --config PATH              Load from config JSON
  --provider NAME            Provider override
  --project-id ID            GCP project ID (Vertex AI)
  --api-key KEY              API key (OpenAI)

# preview
preview [OPTIONS]
  --spec PATH                Image specification JSON (required)
  --theme NAME               Theme name/path (required)
  --themes LIST              Multiple themes (for comparison)
  --id ID                    Specific image ID
  --ids LIST                 Multiple image IDs
  --category NAME            Filter by category
  --compare                  Side-by-side comparison
  --export PATH              Export to file
  --format FORMAT            Export format (text, json, html)
  --show-tokens              Show token counts

# compare
compare [OPTIONS]
  --spec PATH                Image specification JSON
  --output-dir DIR           Directory with generated images
  --image-id ID              Specific image to compare
  --format FORMAT            Output format (html, terminal, grid)
  --output PATH              Output file (for html/grid)
  --interactive              Interactive terminal viewer
  --open                     Auto-open in browser (html)

# Global options (all commands)
  --verbose, -v              Verbose logging
  --quiet, -q                Minimal output
  --log-file PATH            Log to file
  --config-dir PATH          Config directory (default: ./config)
  --help, -h                 Show help
  --version                  Show version
```

---

## Appendix C: Installation & Setup

### Prerequisites

- Python 3.9+
- pip
- Google Cloud SDK (for Vertex AI)
- OpenAI API key (for DALL-E, optional)

### Installation

```bash
# Clone repository
git clone https://github.com/yourname/themed-image-toolkit.git
cd themed-image-toolkit

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install toolkit
pip install -e .

# Verify installation
theme-toolkit --version
```

### Google Cloud Setup (Vertex AI)

```bash
# Authenticate
gcloud auth application-default login

# Set project
gcloud config set project YOUR-PROJECT-ID

# Enable APIs
gcloud services enable aiplatform.googleapis.com
```

### Environment Variables

```bash
# Optional: set defaults
export THEME_TOOLKIT_CONFIG_DIR="$HOME/.theme-toolkit"
export THEME_TOOLKIT_DEFAULT_PROVIDER="vertex-ai"
export THEME_TOOLKIT_GCP_PROJECT="your-project-id"
```

---

## Conclusion

This design specification provides a complete blueprint for building a flexible, powerful themed image generation toolkit. The system separates semantic content from visual style, enabling rapid iteration and A/B testing of visual approaches.

**Key Benefits:**

1. **Declarative configuration** - All inputs in version-controllable JSON
2. **Separation of concerns** - Content independent from style
3. **Multi-provider support** - Not locked to single AI platform
4. **Iterative workflow** - Test small, scale large
5. **Composable** - Themes layer, specs filter, images organize
6. **Production-ready** - Error handling, retries, logging, reports

**Next Steps:**

1. Review this design document
2. Validate against your use cases
3. Implement Phase 1 (Core Foundation)
4. Test with real themes and specs
5. Iterate based on feedback

This toolkit is based on proven patterns from successful workshop project, adapted for general-purpose use.

---

**Document Version:** 1.0
**Last Updated:** 2026-02-03
**Feedback:** Open GitHub issue or contact author
**License:** MIT

---

**End of Design Specification**
