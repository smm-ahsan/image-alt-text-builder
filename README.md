# Image Alt Text Builder - Image Alt Text Generator for Image SEO and Accessibility

A free, stdlib-only Python CLI that works as an image alt text generator: it builds concise alt attribute variants for your photos and checks their quality, so your image SEO and accessibility both improve without keyword stuffing.

Good alt text helps screen reader users understand your images and helps search engines index them. This tool combines what the image shows, its context, one natural keyword, and your brand into up to three ready-to-use variants, each trimmed to a sensible length and scored.

## What it does

- Builds up to 3 distinct alt text variants from a subject, optional context, an optional keyword, and an optional brand name.
- Includes the keyword naturally once and avoids duplicating words or phrases already present.
- Trims every variant to a maximum length (125 characters by default) at a word boundary.
- Runs quality checks on each variant: warns if it starts with "image of" or "picture of", warns if the keyword is repeated, and warns if it is over the maximum length.
- Scores each variant out of 100 so you can pick the strongest one quickly.
- Works as importable Python functions (`clean_text`, `build_variants`, `quality_warnings`, `trim_to_length`) as well as a command line tool.

## Install

No dependencies. You only need Python 3.

```bash
git clone https://github.com/smm-ahsan/image-alt-text-builder.git
cd image-alt-text-builder
python3 image_alt_text_builder.py --help
```

## Usage

```bash
python3 image_alt_text_builder.py --subject "grilled sea bass with lemon" --context "served on a terrace in Valletta" --keyword "seafood restaurant Malta" --brand "Harbour Kitchen"
```

Real output:

```text
Image alt text variants:
1. Grilled sea bass with lemon, served on a terrace in Valletta - seafood restaurant Malta at Harbour Kitchen
   Length: 106 characters | Score: 100/100
   Warnings: none
2. Grilled sea bass with lemon at Harbour Kitchen, served on a terrace in Valletta - seafood restaurant Malta
   Length: 106 characters | Score: 100/100
   Warnings: none
3. Seafood restaurant Malta, grilled sea bass with lemon, served on a terrace in Valletta at Harbour Kitchen
   Length: 105 characters | Score: 100/100
   Warnings: none
```

### Options

- `--subject` (required): what the image shows, for example `"grilled sea bass with lemon"`.
- `--context`: optional location or action detail, for example `"served on a terrace in Valletta"`.
- `--keyword`: optional keyword to include naturally once.
- `--brand`: optional brand or business name.
- `--max-length`: maximum alt text length in characters (default 125, minimum 20).

## Features

- Image alt text generator with up to three variants per photo, so you can choose the phrasing that fits the page.
- Accessibility quality checks that flag redundant openings like "image of" and "picture of".
- Image SEO support: one natural keyword, a sensible length limit, and no repeated phrases.
- A simple 0 to 100 score per variant based on length and quality warnings.
- Pure Python standard library, no installs, runs anywhere Python 3 runs.
- Tested with unittest: run `python3 -m unittest test_image_alt_text_builder -v`.

## Alt text best practices

- Describe the image itself: say what a person who cannot see it needs to know, in plain words.
- Do not start with "image of" or "picture of" - screen readers already announce that it is an image.
- Use a keyword only when it fits naturally, and only once. Keyword stuffing hurts both accessibility and image SEO.
- Keep it concise. Around 125 characters is a practical target for most photos.
- Decorative images that add no information should have an empty alt attribute (`alt=""`) so screen readers skip them.
- Do not repeat the caption word for word; alt text and captions serve different purposes.
- Write different alt text for different images, even on the same page.

## Who it is for

Website owners, social media managers, restaurants, freelancers, and small businesses in Malta, Pakistan, and anywhere else who publish photos and want accessible, search-friendly alt attributes without guesswork.

## License

MIT License, Copyright (c) 2026 SMM Ahsan. See the LICENSE file.
