# WebXR-Demo-Aframe
its demo application made with WebXr and Aframe.

Live Demo: https://najaf93.github.io/WebXR-Demo-Aframe/

## Aashirvaad Product Scraper

This repository also includes a Python scraper for Aashirvaad products:

- **Scraper**: `scripts/aashirvaad_scraper.py` and `scripts/aashirvaad_scraper_simple.py`
- **Output**: `data/aashirvaad_products.json` (42 products scraped)
- **Documentation**: See `README_SCRAPER.md` for details

### Quick Start

```bash
# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run scraper
python scripts/aashirvaad_scraper_simple.py --output data/aashirvaad_products.json

# Test output
python scripts/test_scraper.py data/aashirvaad_products.json
```
