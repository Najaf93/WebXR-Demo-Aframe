#!/usr/bin/env python3
"""
Test script for Aashirvaad scraper output.
Validates that the JSON file exists, is valid JSON, and contains required data.
"""

import json
import sys
from pathlib import Path


def test_scraper_output(json_path: str):
    """Test the scraper output JSON file."""
    print(f"Testing scraper output: {json_path}")
    
    # Check if file exists
    file_path = Path(json_path)
    if not file_path.exists():
        print(f"❌ FAIL: Output file does not exist: {json_path}")
        return False
    
    # Try to load and parse JSON
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ FAIL: Invalid JSON format: {e}")
        return False
    except Exception as e:
        print(f"❌ FAIL: Error reading file: {e}")
        return False
    
    # Check if it's a list
    if not isinstance(data, list):
        print(f"❌ FAIL: JSON root should be a list, got {type(data)}")
        return False
    
    # Check minimum number of products
    if len(data) < 10:
        print(f"❌ FAIL: Expected at least 10 products, got {len(data)}")
        return False
    
    # Check required fields for each product
    required_fields = ['name', 'image_url', 'product_url', 'brand']
    
    for i, product in enumerate(data):
        if not isinstance(product, dict):
            print(f"❌ FAIL: Product {i} should be a dict, got {type(product)}")
            return False
        
        missing_fields = [field for field in required_fields if field not in product]
        if missing_fields:
            print(f"❌ FAIL: Product {i} missing required fields: {missing_fields}")
            return False
        
        # Check field types and values
        if not isinstance(product['name'], str) or not product['name'].strip():
            print(f"❌ FAIL: Product {i} has invalid name: {product['name']}")
            return False
        
        if not isinstance(product['image_url'], str) or not product['image_url'].strip():
            print(f"❌ FAIL: Product {i} has invalid image_url: {product['image_url']}")
            return False
        
        if not isinstance(product['product_url'], str) or not product['product_url'].strip():
            print(f"❌ FAIL: Product {i} has invalid product_url: {product['product_url']}")
            return False
        
        if not isinstance(product['brand'], str) or product['brand'] != 'Aashirvaad':
            print(f"❌ FAIL: Product {i} has invalid brand: {product['brand']}")
            return False
        
        # Check URL format
        if not product['image_url'].startswith('http'):
            print(f"❌ FAIL: Product {i} image_url should be absolute: {product['image_url']}")
            return False
        
        if not product['product_url'].startswith('http'):
            print(f"❌ FAIL: Product {i} product_url should be absolute: {product['product_url']}")
            return False
    
    # Check for duplicate URLs
    product_urls = [product['product_url'] for product in data]
    if len(product_urls) != len(set(product_urls)):
        print(f"❌ FAIL: Duplicate product URLs found")
        return False
    
    # Check for duplicate names (optional, but good to warn)
    names = [product['name'].lower().strip() for product in data]
    unique_names = set(names)
    if len(names) != len(unique_names):
        print(f"⚠️  WARNING: Some products have duplicate names")
    
    print(f"✅ PASS: All tests passed!")
    print(f"   - Found {len(data)} products")
    print(f"   - All required fields present")
    print(f"   - All URLs are absolute")
    print(f"   - No duplicate product URLs")
    print(f"   - All products have brand 'Aashirvaad'")
    
    # Show sample
    print(f"\nSample products:")
    for i, product in enumerate(data[:3]):
        print(f"   {i+1}. {product['name']}")
        print(f"      Category: {product.get('category', 'N/A')}")
        print(f"      Image: {product['image_url']}")
    
    return True


if __name__ == '__main__':
    json_path = sys.argv[1] if len(sys.argv) > 1 else 'data/aashirvaad_products.json'
    success = test_scraper_output(json_path)
    sys.exit(0 if success else 1)