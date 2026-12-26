#!/usr/bin/env python3
"""Build concise image alt text variants and check their quality.

A stdlib-only CLI for SEO, accessibility, social media, and website
owners who need clear alt attribute text without keyword stuffing.
"""

import argparse
import re
import sys

REDUNDANT_PREFIXES = ("image of", "picture of", "photo of", "photograph of")


def clean_text(text):
    """Normalize whitespace and strip surrounding punctuation spaces."""
    if not text:
        return ""
    cleaned = re.sub(r"\s+", " ", str(text)).strip()
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    return cleaned.strip(" .")


def trim_to_length(text, max_length):
    """Trim text to max_length at a word boundary where possible."""
    text = clean_text(text)
    if max_length < 1:
        raise ValueError("max_length must be at least 1")
    if len(text) <= max_length:
        return text
    cut = text[:max_length].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0].rstrip(" ,;:-")
    return cut


def _contains(haystack, needle):
    return needle.lower() in haystack.lower()


def _join_parts(parts):
    """Join non-empty, non-duplicate parts with commas, then capitalize."""
    seen = []
    for part in parts:
        part = clean_text(part)
        if not part:
            continue
        if any(_contains(existing, part) or _contains(part, existing) and len(part) <= len(existing)
               for existing in seen):
            # Skip a part already covered by an earlier, longer part.
            # Keep a longer part that adds detail beyond an earlier one.
            if any(_contains(existing, part) for existing in seen):
                continue
        seen.append(part)
    text = ", ".join(seen)
    if text:
        text = text[0].upper() + text[1:]
    return text


def _with_keyword(text, keyword):
    """Insert keyword once, naturally, if it is not already present."""
    keyword = clean_text(keyword)
    if not keyword or _contains(text, keyword):
        return text
    if not text:
        return keyword[0].upper() + keyword[1:]
    return f"{text} - {keyword}"


def _with_brand(text, brand):
    brand = clean_text(brand)
    if not brand or _contains(text, brand):
        return text
    if not text:
        return brand
    return f"{text} at {brand}"


def quality_warnings(text, keyword="", max_length=125):
    """Return a list of quality warnings for one alt text string."""
    warnings = []
    cleaned = clean_text(text)
    lower = cleaned.lower()
    for prefix in REDUNDANT_PREFIXES:
        if lower.startswith(prefix + " ") or lower == prefix:
            warnings.append(
                f"Starts with '{prefix}' - screen readers already announce images, so describe the content directly."
            )
            break
    keyword = clean_text(keyword)
    if keyword:
        count = lower.count(keyword.lower())
        if count > 1:
            warnings.append(
                f"Keyword '{keyword}' is repeated {count} times - use it once, naturally."
            )
    if len(cleaned) > max_length:
        warnings.append(
            f"Length {len(cleaned)} exceeds max length {max_length} - shorten it."
        )
    if not cleaned:
        warnings.append("Alt text is empty - only use empty alt for decorative images.")
    return warnings


def score_variant(text, keyword="", max_length=125):
    """Score a variant from 0 to 100 based on simple quality checks."""
    cleaned = clean_text(text)
    if not cleaned:
        return 0
    score = 100
    warnings = quality_warnings(cleaned, keyword=keyword, max_length=max_length)
    score -= 25 * len(warnings)
    if len(cleaned) < 20:
        score -= 15
    elif len(cleaned) > max_length:
        score -= 10
    words = cleaned.split()
    if len(words) < 3:
        score -= 10
    return max(0, min(100, score))


def build_variants(subject, context="", keyword="", brand="", max_length=125):
    """Build up to 3 distinct alt text variants, each within max_length."""
    subject = clean_text(subject)
    if not subject:
        raise ValueError("subject must not be empty")
    if max_length < 20:
        raise ValueError("max_length must be at least 20")

    context = clean_text(context)
    keyword = clean_text(keyword)
    brand = clean_text(brand)

    candidates = []

    # Variant 1: subject + context, then keyword, then brand.
    v1 = _join_parts([subject, context])
    v1 = _with_keyword(v1, keyword)
    v1 = _with_brand(v1, brand)
    candidates.append(v1)

    # Variant 2: subject with brand first, context after.
    if brand or context:
        v2 = _join_parts([subject])
        v2 = _with_brand(v2, brand)
        if context and not _contains(v2, context):
            v2 = f"{v2}, {context}"
        v2 = _with_keyword(v2, keyword)
        candidates.append(v2)

    # Variant 3: keyword-led when a keyword exists, otherwise subject only
    # with context phrased after a dash.
    if keyword and not _contains(subject, keyword):
        v3 = _join_parts([keyword, subject, context])
        v3 = _with_brand(v3, brand)
        candidates.append(v3)
    elif context:
        v3 = f"{_join_parts([subject])} - {context}"
        v3 = _with_brand(v3, brand)
        candidates.append(v3)

    variants = []
    seen_lower = set()
    for candidate in candidates:
        trimmed = trim_to_length(candidate, max_length)
        key = trimmed.lower()
        if trimmed and key not in seen_lower:
            seen_lower.add(key)
            variants.append(trimmed)
        if len(variants) >= 3:
            break
    return variants


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Build concise image alt text variants for image SEO and accessibility, with quality checks."
    )
    parser.add_argument("--subject", required=True,
                        help="What the image shows, e.g. 'grilled sea bass with lemon'")
    parser.add_argument("--context", default="",
                        help="Optional location or action detail, e.g. 'served on a terrace in Valletta'")
    parser.add_argument("--keyword", default="",
                        help="Optional keyword to include naturally once")
    parser.add_argument("--brand", default="",
                        help="Optional brand or business name")
    parser.add_argument("--max-length", type=int, default=125,
                        help="Maximum alt text length in characters (default: 125, minimum: 20)")
    args = parser.parse_args(argv)

    if not clean_text(args.subject):
        parser.error("--subject must not be empty")
    if args.max_length < 20:
        parser.error("--max-length must be at least 20")

    variants = build_variants(
        subject=args.subject,
        context=args.context,
        keyword=args.keyword,
        brand=args.brand,
        max_length=args.max_length,
    )

    print("Image alt text variants:")
    for index, variant in enumerate(variants, start=1):
        score = score_variant(variant, keyword=args.keyword, max_length=args.max_length)
        print(f"{index}. {variant}")
        print(f"   Length: {len(variant)} characters | Score: {score}/100")
        warnings = quality_warnings(variant, keyword=args.keyword, max_length=args.max_length)
        if warnings:
            for warning in warnings:
                print(f"   Warning: {warning}")
        else:
            print("   Warnings: none")

    # Also check the raw subject, so redundant phrasing is flagged even
    # though the generated variants keep the user's own wording.
    subject_warnings = quality_warnings(args.subject, keyword=args.keyword,
                                        max_length=args.max_length)
    extra = [w for w in subject_warnings if "Starts with" in w]
    if extra:
        print("\nNote on your subject wording:")
        for warning in extra:
            print(f"- {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
