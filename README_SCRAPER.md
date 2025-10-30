# Aashirvaad Product Scraper

A Python script to scrape all product names and primary image URLs from https://aashirvaad.com/ and output a single JSON file.

## Files Added

- `scripts/aashirvaad_scraper.py` - Main scraper with full crawling capability
- `scripts/aashirvaad_scraper_simple.py` - Simplified version targeting known products
- `scripts/test_scraper.py` - Test script to validate output
- `requirements.txt` - Python dependencies
- `data/.gitkeep` - Keeps data directory in git
- `data/aashirvaad_products.json` - Generated output (gitignored)

## Usage

### Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run Scraper

```bash
# Simple version (recommended - faster, targets known products)
python scripts/aashirvaad_scraper_simple.py --output data/aashirvaad_products.json

# Full crawler version (slower, discovers all URLs)
python scripts/aashirvaad_scraper.py --output data/aashirvaad_products.json
```

### Test Output

```bash
python scripts/test_scraper.py data/aashirvaad_products.json
```

## Output Format

The scraper generates a JSON array of product objects:

```json
[
  {
    "name": "Aashirvaad's MP Chakki Atta",
    "image_url": "https://s7ap1.scene7.com/is/image/itcportalprod/desktop%20mp%20chakki%20final?fmt=webp-alpha&wid=1366",
    "product_url": "https://aashirvaad.com/content/itc-foods-brands/aashirvaad/language-masters/us/en/header-pages/our-products/atta/mp-chakki-atta.html",
    "category": "Atta",
    "brand": "Aashirvaad"
  }
]
```

## Features

- **Polite crawling**: Respects rate limits with 1+ second delays
- **Error handling**: Retries failed requests 3 times with exponential backoff
- **Deduplication**: Ensures no duplicate product URLs
- **Validation**: Skips products missing required name or image
- **Category extraction**: Infers category from URL structure
- **Absolute URLs**: All URLs are normalized to absolute form

## Categories Discovered

- Atta (12 products)
- Salt (6 products) 
- Instant Meals (4 products)
- Instant Mixes (6 products)
- Frozen Naans & Parathas (4 products)
- Basic Spices (6 products)
- Millets (2 products)
- Rava (2 products)

Total: 42 unique products

## Dependencies

- Python 3.10+
- requests >= 2.28.0
- beautifulsoup4 >= 4.11.0
- lxml >= 4.9.0
- tenacity >= 8.0.0

## Notes

- The simple version is recommended for most use cases as it targets known product URLs
- The full crawler version can discover additional products but takes longer
- Image URLs point to Adobe Scene7 CDN and are confirmed accessible
- Some products may have duplicate names but unique URLs