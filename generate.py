#!/usr/bin/env python3
"""
Themed Image Generation Toolkit
Simple wrapper around nano-banana for themed batch image generation
"""

import difflib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

import click


def load_json(path: str) -> dict:
    """Load and parse JSON file"""
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        click.echo(f"❌ Error: File not found: {path}", err=True)
        sys.exit(1)
    except json.JSONDecodeError as e:
        click.echo(f"❌ Error: Invalid JSON in {path}: {e}", err=True)
        sys.exit(1)


def validate_theme(theme: dict, path: str) -> None:
    """Validate theme has required fields"""
    required = ["name", "description", "prompt"]
    missing = [f for f in required if f not in theme]
    if missing:
        click.echo(f"❌ Error: Theme {path} missing required fields: {missing}", err=True)
        sys.exit(1)


def validate_spec(spec: dict, path: str) -> None:
    """Validate spec has required fields"""
    if "name" not in spec:
        click.echo(f"❌ Error: Spec {path} missing 'name' field", err=True)
        sys.exit(1)
    if "images" not in spec or not spec["images"]:
        click.echo(f"❌ Error: Spec {path} missing 'images' array or it's empty", err=True)
        sys.exit(1)

    for idx, img in enumerate(spec["images"]):
        required = ["id", "title", "prompt"]
        missing = [f for f in required if f not in img]
        if missing:
            click.echo(f"❌ Error: Image #{idx+1} in {path} missing fields: {missing}", err=True)
            sys.exit(1)


def find_palette_file(theme_path: str) -> Optional[Path]:
    """
    Look for a palette file with the same base name as the theme file
    Example: themes/corporate-nordic.json -> themes/corporate-nordic-palette.png or .jpg
    """
    theme_path_obj = Path(theme_path)

    # Check for both PNG and JPG palette files
    for ext in ['.png', '.jpg']:
        palette_path = theme_path_obj.parent / f"{theme_path_obj.stem}-palette{ext}"
        if palette_path.exists():
            return palette_path

    return None


def archive_existing_file(output_path: Path) -> None:
    """
    Archive existing file by moving it to archive/ subdirectory with timestamp suffix
    Format: original-name-YYYY-MM-DD-HH-MM.ext
    """
    if not output_path.exists():
        return

    # Create archive directory in the same parent as the output file
    archive_dir = output_path.parent / "archive"
    archive_dir.mkdir(exist_ok=True)

    # Generate timestamp suffix
    timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M")

    # Create archived filename: base-YYYY-MM-DD-HH-MM.ext
    stem = output_path.stem  # filename without extension
    ext = output_path.suffix  # extension including the dot
    archived_name = f"{stem}-{timestamp}{ext}"
    archived_path = archive_dir / archived_name

    # Move the file
    shutil.move(str(output_path), str(archived_path))
    click.echo(f"     📦 Archived existing file to {archived_path}")


def load_generation_log(log_path: Path) -> List[dict]:
    """Load generation log from JSONL file"""
    if not log_path.exists():
        return []

    entries = []
    try:
        with open(log_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    except Exception as e:
        click.echo(f"⚠️  Warning: Could not read log file: {e}", err=True)

    return entries


def append_to_log(log_path: Path, entry: dict) -> None:
    """Append generation entry to JSONL log file"""
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, 'a') as f:
            f.write(json.dumps(entry) + '\n')
    except Exception as e:
        click.echo(f"⚠️  Warning: Could not write to log file: {e}", err=True)


def find_previous_prompt(log_entries: List[dict], image_id: str, theme: str) -> Optional[Tuple[str, str]]:
    """
    Find the most recent prompt for this image_id + theme combination
    Returns tuple of (prompt, timestamp) or None
    """
    # Search in reverse order (most recent first)
    for entry in reversed(log_entries):
        if entry.get('image_id') == image_id and entry.get('theme') == theme:
            return (entry.get('prompt'), entry.get('timestamp'))
    return None


def show_prompt_diff(old_prompt: str, new_prompt: str) -> None:
    """Show diff between old and new prompts"""
    if old_prompt == new_prompt:
        return

    # Generate unified diff
    old_lines = old_prompt.splitlines(keepends=True)
    new_lines = new_prompt.splitlines(keepends=True)

    diff = list(difflib.unified_diff(
        old_lines,
        new_lines,
        fromfile='previous',
        tofile='current',
        lineterm=''
    ))

    if diff:
        click.echo("     📝 Prompt changed since last generation:")
        for line in diff[2:]:  # Skip the file headers
            line = line.rstrip()
            if line.startswith('-'):
                click.echo(f"        {click.style(line, fg='red')}")
            elif line.startswith('+'):
                click.echo(f"        {click.style(line, fg='green')}")
            elif line.startswith('@@'):
                click.echo(f"        {click.style(line, dim=True)}")


def generate_image(combined_prompt: str, output_path: Path, palette_path: Optional[Path] = None, aspect_ratio: Optional[str] = None) -> bool:
    """
    Call nano-banana to generate image
    Returns True if successful, False otherwise
    """
    try:
        # Add aspect ratio to prompt if provided (Gemini supports this in the prompt)
        final_prompt = combined_prompt
        if aspect_ratio:
            final_prompt = f"[aspect ratio: {aspect_ratio}] {combined_prompt}"

        cmd = ["nano-banana", final_prompt, "--output", str(output_path)]

        # Add palette if provided
        if palette_path and palette_path.exists():
            cmd.extend(["--palette", str(palette_path)])

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode != 0:
            click.echo(f"  ❌ nano-banana failed: {result.stderr.strip()}", err=True)
            return False

        return True

    except FileNotFoundError:
        click.echo("❌ Error: 'nano-banana' command not found. Is it installed?", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"  ❌ Unexpected error: {e}", err=True)
        return False


@click.command()
@click.option("--spec", required=True, help="Path to image specification JSON file")
@click.option("--theme", "theme_path", help="Path to single theme JSON file")
@click.option("--themes", "themes_paths", help="Comma-separated list of theme JSON files")
@click.option("--output", help="Output directory for generated images (required unless --dry-run)")
@click.option("--dry-run", is_flag=True, help="Preview prompts without generating images")
@click.option("--ids", help="Comma-separated list of image IDs to generate (optional filter)")
def main(spec: str, theme_path: Optional[str], themes_paths: Optional[str],
         output: Optional[str], dry_run: bool, ids: Optional[str]):
    """
    Generate themed images by combining theme styles with image specifications.

    Examples:

      # Single theme
      ./generate.py --spec specs/workshop.json --theme themes/corporate.json --output output/

      # Multiple themes
      ./generate.py --spec specs/workshop.json --themes themes/corporate.json,themes/keith.json --output output/

      # Dry run (preview prompts)
      ./generate.py --spec specs/workshop.json --theme themes/corporate.json --dry-run

      # Generate specific images only
      ./generate.py --spec specs/workshop.json --theme themes/corporate.json --ids slide-01,slide-03 --output output/
    """

    # Validate arguments
    if not theme_path and not themes_paths:
        click.echo("❌ Error: Must specify either --theme or --themes", err=True)
        sys.exit(1)

    if theme_path and themes_paths:
        click.echo("❌ Error: Specify either --theme or --themes, not both", err=True)
        sys.exit(1)

    if not dry_run and not output:
        click.echo("❌ Error: --output is required (unless using --dry-run)", err=True)
        sys.exit(1)

    theme_list = [theme_path] if theme_path else themes_paths.split(",")
    theme_list = [t.strip() for t in theme_list]

    # Parse image ID filter
    id_filter = set(ids.split(",")) if ids else None

    # Load and validate spec
    click.echo(f"📋 Loading spec: {spec}")
    spec_data = load_json(spec)
    validate_spec(spec_data, spec)

    total_images = len(spec_data["images"])
    if id_filter:
        filtered_count = len([img for img in spec_data["images"] if img["id"] in id_filter])
        click.echo(f"   {filtered_count} images selected (filtered from {total_images})")
    else:
        click.echo(f"   {total_images} images found")

    # Process each theme
    for theme_path in theme_list:
        click.echo(f"\n🎨 Loading theme: {theme_path}")
        theme = load_json(theme_path)
        validate_theme(theme, theme_path)
        click.echo(f"   {theme['name']}: {theme['description']}")

        # Check for palette file
        palette_path = find_palette_file(theme_path)
        if palette_path:
            click.echo(f"   🎨 Found palette file: {palette_path}")

        # Create output directory for this theme
        if dry_run:
            theme_output = Path("output") / theme["name"]  # Dummy path for dry-run
            log_path = None
        else:
            theme_output = Path(output) / theme["name"]
            theme_output.mkdir(parents=True, exist_ok=True)

            # Set up generation log
            log_path = Path(output) / "generation-log.jsonl"
            log_entries = load_generation_log(log_path)

        # Generate each image
        success_count = 0
        fail_count = 0

        for image in spec_data["images"]:
            # Skip if filtering by IDs
            if id_filter and image["id"] not in id_filter:
                continue

            # Combine prompts
            final_prompt = f'{theme["prompt"]}. {image["prompt"]}'
            output_path = theme_output / f'{image["id"]}.png'

            # Get aspect ratio if specified
            aspect_ratio = image.get("aspect_ratio")

            click.echo(f'\n  🖼️  {image["id"]}: {image["title"]}')

            if dry_run:
                click.echo(f'     Prompt: {final_prompt}')
                click.echo(f'     Output: {output_path}')
                if aspect_ratio:
                    click.echo(f'     Aspect Ratio: {aspect_ratio}')
            else:
                # Check for previous prompt and show diff if changed
                prev_result = find_previous_prompt(log_entries, image["id"], theme["name"])
                if prev_result:
                    prev_prompt, prev_timestamp = prev_result
                    show_prompt_diff(prev_prompt, final_prompt)

                # Archive existing file before generating new one
                archive_existing_file(output_path)

                if generate_image(final_prompt, output_path, palette_path, aspect_ratio):
                    click.echo(f'     ✅ Saved to {output_path}')
                    success_count += 1

                    # Log the generation
                    log_entry = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "image_id": image["id"],
                        "theme": theme["name"],
                        "output_path": str(output_path.resolve()),
                        "prompt": final_prompt
                    }
                    append_to_log(log_path, log_entry)
                else:
                    fail_count += 1

        if not dry_run:
            click.echo(f"\n  📊 Theme {theme['name']}: {success_count} successful, {fail_count} failed")

    # Final summary
    if not dry_run:
        click.echo(f"\n✨ Done! Images saved to: {output}/")
    else:
        click.echo(f"\n✨ Dry run complete. Use without --dry-run to generate images.")


if __name__ == "__main__":
    main()
