#!/usr/bin/env python3
"""
Aashirvaad Product Scraper

Scrapes all product names and primary image URLs from https://aashirvaad.com/
and outputs a single JSON file.

Usage: python scripts/aashirvaad_scraper.py --output data/aashirvaad_products.json
"""

import argparse
import json
import random
import time
import urllib.parse
from pathlib import Path
from typing import Dict, List, Optional, Set

import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential


class AashirvaadScraper:
    def __init__(self, base_url: str = "https://aashirvaad.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; AashirvaadScraper/1.0; +https://example.com/bot)'
        })
        self.visited_urls: Set[str] = set()
        self.product_urls: Set[str] = set()
        self.products: List[Dict] = []
        
    def _make_request(self, url: str) -> Optional[requests.Response]:
        """Make HTTP request with retry logic."""
        @retry(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=4, max=10)
        )
        def _request():
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response
        
        try:
            return _request()
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
            return None
    
    def _get_absolute_url(self, url: str) -> str:
        """Convert relative URL to absolute URL."""
        if url.startswith('http'):
            return url
        return urllib.parse.urljoin(self.base_url, url)
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL by removing query parameters and fragments."""
        parsed = urllib.parse.urlparse(url)
        return urllib.parse.urlunparse((
            parsed.scheme, parsed.netloc, parsed.path, '', '', ''
        ))
    
    def _extract_product_name(self, soup: BeautifulSoup, url: str) -> Optional[str]:
        """Extract product name from page."""
        # Try title tag first (clean it)
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
            # Remove common suffixes like "At Best Price Online | Aashirvaad"
            name = title.split(' | ')[0].split(' at ')[0]
            name = name.replace('Buy ', '').replace('Refined ', '').strip()
            if name and len(name) > 3:
                return name
        
        # Try to find h1 or h2 with product name
        for tag in soup.find_all(['h1', 'h2']):
            text = tag.get_text().strip()
            if text and len(text) > 3 and not text.lower().startswith(('step', 'advantage', 'benefit')):
                return text
        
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
    
    def _is_product_detail_page(self, url: str) -> bool:
        """Check if URL is likely a product detail page."""
        path = urllib.parse.urlparse(url).path
        # Product detail pages usually have more depth in the URL
        return '/our-products/' in path and path.count('/') >= 4
    
    def _discover_urls(self, soup: BeautifulSoup, current_url: str) -> List[str]:
        """Discover relevant URLs from current page."""
        urls = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            absolute_url = self._get_absolute_url(href)
            normalized_url = self._normalize_url(absolute_url)
            
            # Only include URLs from the same domain
            if not normalized_url.startswith(self.base_url):
                continue
            
            # Skip certain URLs
            if any(skip in normalized_url.lower() for skip in ['mailto:', 'tel:', 'javascript:', '#']):
                continue
            
            # Focus on product-related URLs
            if '/our-products/' in normalized_url:
                urls.append(normalized_url)
        
        return list(set(urls))
    
    def _scrape_product(self, url: str) -> Optional[Dict]:
        """Scrape a single product page."""
        print(f"Scraping product: {url}")
        
        response = self._make_request(url)
        if not response:
            return None
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        name = self._extract_product_name(soup, url)
        image_url = self._extract_product_image(soup)
        category = self._extract_category(url)
        
        if not name or not image_url:
            print(f"  Skipped: missing name or image - name={name}, image={image_url}")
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
    
    def scrape(self) -> List[Dict]:
        """Main scraping method."""
        print("Starting Aashirvaad product scraper...")
        
        # Start from main pages
        start_urls = [
            f"{self.base_url}/",
            f"{self.base_url}/our-products.html"
        ]
        
        url_queue = list(set(self._normalize_url(url) for url in start_urls))
        
        while url_queue:
            current_url = url_queue.pop(0)
            
            if current_url in self.visited_urls:
                continue
            
            self.visited_urls.add(current_url)
            print(f"\nVisiting: {current_url}")
            
            # Add delay to be polite
            time.sleep(1 + random.uniform(0, 1))
            
            response = self._make_request(current_url)
            if not response:
                continue
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Discover new URLs
            new_urls = self._discover_urls(soup, current_url)
            for url in new_urls:
                if url not in self.visited_urls and url not in url_queue:
                    url_queue.append(url)
            
            # If this is a product detail page, scrape it
            if self._is_product_detail_page(current_url):
                if current_url not in self.product_urls:
                    self.product_urls.add(current_url)
                    product = self._scrape_product(current_url)
                    if product:
                        self.products.append(product)
        
        # Deduplicate products by URL (should already be unique, but just in case)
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
    parser = argparse.ArgumentParser(description='Scrape Aashirvaad products')
    parser.add_argument('--output', '-o', 
                       default='data/aashirvaad_products.json',
                       help='Output JSON file path')
    
    args = parser.parse_args()
    
    scraper = AashirvaadScraper()
    products = scraper.scrape()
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