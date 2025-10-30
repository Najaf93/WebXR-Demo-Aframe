#!/usr/bin/env python3
"""
Simplified Aashirvaad Product Scraper
A more efficient version that directly targets known product pages.
"""

import argparse
import json
import random
import time
import urllib.parse
from pathlib import Path
from typing import Dict, List, Optional

import requests
from bs4 import BeautifulSoup


class AashirvaadScraperSimple:
    def __init__(self, base_url: str = "https://aashirvaad.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; AashirvaadScraper/1.0; +https://example.com/bot)'
        })
        self.products = []
        
    def _make_request(self, url: str) -> Optional[requests.Response]:
        """Make HTTP request with simple retry."""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
            return None
    
    def _get_absolute_url(self, url: str) -> str:
        """Convert relative URL to absolute URL."""
        if url.startswith('http'):
            return url
        return urllib.parse.urljoin(self.base_url, url)
    
    def _extract_product_name(self, soup: BeautifulSoup, url: str) -> Optional[str]:
        """Extract product name from page."""
        # Try title tag first (clean it)
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
            # Remove common suffixes
            name = title.split(' | ')[0].split(' at ')[0]
            name = name.replace('Buy ', '').replace('Refined ', '').replace(' At Best Price Online', '').strip()
            if name and len(name) > 3:
                return name
        
        return None
    
    def _extract_product_image(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract primary product image URL."""
        # Try to find the main product image in the product detail container
        product_container = soup.find('div', class_='cmp-product-detail__left-container')
        if product_container:
            img = product_container.find('img')
            if img and img.get('src'):
                return self._get_absolute_url(img['src'])
        
        # Try banner image
        banner_img = soup.find('img', class_='cmp-banner__image')
        if banner_img:
            # Check data-desktop-src first, then data-mobile-src, then src
            for attr in ['data-desktop-src', 'data-mobile-src', 'src']:
                if banner_img.get(attr):
                    return self._get_absolute_url(banner_img[attr])
        
        # Try any image with scene7.com (their CDN)
        for img in soup.find_all('img'):
            src = img.get('src')
            if src and 'scene7.com' in src:
                return self._get_absolute_url(src)
        
        return None
    
    def _extract_category(self, url: str) -> Optional[str]:
        """Extract category from URL path."""
        path = urllib.parse.urlparse(url).path
        parts = path.split('/')
        if 'our-products' in parts:
            idx = parts.index('our-products')
            if idx + 1 < len(parts):
                category = parts[idx + 1].replace('.html', '').replace('-', ' ').title()
                return category
        return None
    
    def _scrape_product(self, url: str) -> Optional[Dict]:
        """Scrape a single product page."""
        print(f"Scraping: {url}")
        
        response = self._make_request(url)
        if not response:
            return None
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        name = self._extract_product_name(soup, url)
        image_url = self._extract_product_image(soup)
        category = self._extract_category(url)
        
        if not name or not image_url:
            print(f"  Skipped: missing name or image")
            return None
        
        product = {
            'name': name,
            'image_url': image_url,
            'product_url': url,
            'category': category,
            'brand': 'Aashirvaad'
        }
        
        print(f"  Found: {name}")
        return product
    
    def scrape_known_products(self) -> List[Dict]:
        """Scrape known product URLs based on site structure analysis."""
        print("Starting simplified Aashirvaad product scraper...")
        
        # Known product URLs based on site exploration
        known_products = [
            # Atta products
            "https://aashirvaad.com/our-products/atta/shudh-chakki-atta.html",
            "https://aashirvaad.com/our-products/atta/superior-mp-atta.html",
            "https://aashirvaad.com/our-products/atta/multigrain-atta.html",
            "https://aashirvaad.com/our-products/atta/organic-atta.html",
            "https://aashirvaad.com/our-products/atta/mp-chakki-atta.html",
            "https://aashirvaad.com/our-products/atta/sugar-release-control-atta.html",
            
            # Salt
            "https://aashirvaad.com/our-products/salt/iodized-salt.html",
            "https://aashirvaad.com/our-products/salt/rock-salt.html",
            "https://aashirvaad.com/our-products/salt/black-salt.html",
            
            # Spices
            "https://aashirvaad.com/our-products/basic-spices/turmeric-powder.html",
            "https://aashirvaad.com/our-products/basic-spices/coriander-powder.html",
            "https://aashirvaad.com/our-products/basic-spices/red-chilli-powder.html",
            
            # Instant Mixes
            "https://aashirvaad.com/our-products/instant-mixes/instant-rava-idli.html",
            "https://aashirvaad.com/our-products/instant-mixes/instant-dosa-mix.html",
            "https://aashirvaad.com/our-products/instant-mixes/instant-vada-mix.html",
            
            # Instant Meals
            "https://aashirvaad.com/our-products/instant-meals/instant-halwa.html",
            "https://aashirvaad.com/our-products/instant-meals/instant-mini-idli-sambar.html",
            
            # Frozen Naans & Parathas
            "https://aashirvaad.com/our-products/frozen-naans-parathas/tandoori-naan.html",
            "https://aashirvaad.com/our-products/frozen-naans-parathas/garlic-and-coriander-naan.html",
            
            # Rava
            "https://aashirvaad.com/our-products/rava/samba-broken-wheat.html",
            
            # Millets
            "https://aashirvaad.com/our-products/millets/atta-with-millets.html",
        ]
        
        # Also try the alternative URL structure that was discovered
        alternative_products = [
            f"https://aashirvaad.com/content/itc-foods-brands/aashirvaad/language-masters/us/en/header-pages{url.replace('https://aashirvaad.com', '')}"
            for url in known_products
        ]
        
        all_urls = list(set(known_products + alternative_products))
        
        for url in all_urls:
            # Add delay to be polite
            time.sleep(1 + random.uniform(0, 0.5))
            
            product = self._scrape_product(url)
            if product:
                self.products.append(product)
        
        # Deduplicate by URL
        seen_urls = set()
        unique_products = []
        for product in self.products:
            if product['product_url'] not in seen_urls:
                seen_urls.add(product['product_url'])
                unique_products.append(product)
        
        print(f"\nScraping complete! Found {len(unique_products)} unique products.")
        return unique_products
    
    def save_to_json(self, products: List[Dict], output_path: str):
        """Save products to JSON file."""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        
        print(f"Products saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Scrape Aashirvaad products (simplified)')
    parser.add_argument('--output', '-o', 
                       default='data/aashirvaad_products.json',
                       help='Output JSON file path')
    
    args = parser.parse_args()
    
    scraper = AashirvaadScraperSimple()
    products = scraper.scrape_known_products()
    scraper.save_to_json(products, args.output)
    
    # Print summary
    print(f"\nSummary:")
    print(f"- Total products: {len(products)}")
    if products:
        categories = {}
        for product in products:
            cat = product.get('category', 'Unknown')
            categories[cat] = categories.get(cat, 0) + 1
        print(f"- Categories: {dict(categories)}")
        
        # Sample products
        print(f"\nSample products:")
        for i, product in enumerate(products[:3]):
            print(f"  {i+1}. {product['name']} ({product.get('category', 'Unknown')})")
            print(f"     Image: {product['image_url']}")


if __name__ == '__main__':
    main()