import cv2
import easyocr
import numpy as np
from PIL import Image
import re
import os
from transformers import pipeline

class ReceiptAnalyzer:
    """AI-powered receipt analysis for carbon footprint calculation"""
    
    def __init__(self):
        # Initialize EasyOCR reader
        self.reader = easyocr.Reader(['en'])
        
        # Initialize product classifier
        self.classifier = pipeline("text-classification", 
                                 model="distilbert-base-uncased")
        
        # Carbon emission factors (kg CO2 per unit)
        self.emission_factors = {
            'meat': 27.0,      # per kg
            'dairy': 3.2,      # per kg  
            'vegetables': 2.0, # per kg
            'fruits': 1.5,     # per kg
            'electronics': 50.0, # per item
            'clothing': 15.0,  # per item
            'general': 10.0    # default
        }
    
    def preprocess_image(self, image_path):
        """Enhance receipt image for better OCR accuracy"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("Could not load image")
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Noise reduction
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Thresholding for better contrast
            _, threshold = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            return threshold
            
        except Exception as e:
            print(f"Image preprocessing error: {e}")
            return None
    
    def extract_text(self, image_path):
        """Extract text from receipt using OCR"""
        try:
            processed_image = self.preprocess_image(image_path)
            if processed_image is None:
                return ""
            
            # Perform OCR
            results = self.reader.readtext(processed_image, detail=1)
            
            extracted_text = []
            for (bbox, text, confidence) in results:
                if confidence > 0.6:  # Filter low-confidence results
                    extracted_text.append(text.strip())
            
            return ' '.join(extracted_text)
            
        except Exception as e:
            print(f"OCR extraction error: {e}")
            return ""
    
    def parse_receipt_data(self, text):
        """Parse extracted text to identify products and prices"""
        # Enhanced pattern matching for receipts
        price_pattern = r'\$?(\d+\.\d{2})|\$?(\d+)\s*(dollars|USD)'
        product_pattern = r'([A-Za-z\s]+?)\s+\$?\d+[\.\d]*'
        
        prices = []
        for match in re.finditer(price_pattern, text, re.IGNORECASE):
            price = match.group(1) or match.group(2)
            if price:
                prices.append(float(price))
        
        products = []
        for match in re.finditer(product_pattern, text):
            product = match.group(1).strip()
            if len(product) > 2:  # Filter out short noise
                products.append(product)
        
        return {
            'products': products,
            'prices': prices,
            'raw_text': text[:1000]  # Limit text length
        }
    
    def categorize_product(self, product_name):
        """Categorize products and assign carbon factors"""
        product_lower = product_name.lower()
        
        # Keyword-based categorization
        category_keywords = {
            'meat': ['beef', 'chicken', 'pork', 'lamb', 'steak', 'bacon', 'sausage'],
            'dairy': ['milk', 'cheese', 'yogurt', 'butter', 'cream'],
            'vegetables': ['broccoli', 'carrot', 'lettuce', 'spinach', 'cabbage'],
            'fruits': ['apple', 'banana', 'orange', 'grape', 'berry'],
            'electronics': ['phone', 'laptop', 'tablet', 'camera', 'tv'],
            'clothing': ['shirt', 'pants', 'dress', 'jacket', 'shoes']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in product_lower for keyword in keywords):
                return category, self.emission_factors[category]
        
        # Default category
        return 'general', self.emission_factors['general']
    
    def calculate_carbon_footprint(self, receipt_data):
        """Calculate carbon emissions from receipt data"""
        total_emissions = 0
        product_details = []
        
        for i, product in enumerate(receipt_data['products']):
            category, factor = self.categorize_product(product)
            
            # Estimate quantity based on price (simplified)
            estimated_quantity = 1.0  # Default to 1 unit/kg
            
            # If we have price information, make better estimates
            if i < len(receipt_data['prices']):
                price = receipt_data['prices'][i]
                # Simple heuristic: higher price might indicate more quantity
                if price > 20:
                    estimated_quantity = 2.0
                elif price > 50:
                    estimated_quantity = 3.0
            
            emissions = factor * estimated_quantity
            total_emissions += emissions
            
            product_details.append({
                'product': product,
                'category': category,
                'carbon_emission': round(emissions, 2),
                'emission_factor': factor,
                'estimated_quantity': estimated_quantity
            })
        
        return {
            'total_emissions': round(total_emissions, 2),
            'product_details': product_details,
            'estimated_cost': sum(receipt_data['prices']) if receipt_data['prices'] else 0
        }
    
    def analyze_receipt(self, image_path):
        """Complete receipt analysis pipeline"""
        try:
            print("🔍 Starting receipt analysis...")
            
            # Step 1: Extract text
            text = self.extract_text(image_path)
            if not text:
                return {'success': False, 'error': 'No text could be extracted from image'}
            
            print(f"📝 Extracted text length: {len(text)} characters")
            
            # Step 2: Parse data
            receipt_data = self.parse_receipt_data(text)
            print(f"🛍️ Found {len(receipt_data['products'])} products")
            
            # Step 3: Calculate carbon footprint
            analysis_result = self.calculate_carbon_footprint(receipt_data)
            print(f"🌱 Total emissions: {analysis_result['total_emissions']} kg CO2")
            
            return {
                'success': True,
                'analysis': analysis_result,
                'extracted_text': text[:500] + '...' if len(text) > 500 else text,
                'products_found': len(receipt_data['products'])
            }
            
        except Exception as e:
            print(f"❌ Receipt analysis error: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# Test the receipt analyzer
if __name__ == "__main__":
    # Simple test
    analyzer = ReceiptAnalyzer()
    print("✅ Receipt analyzer initialized successfully!")
    
    # Test categorization
    test_products = ["Organic Beef", "Fresh Apples", "Smartphone"]
    for product in test_products:
        category, factor = analyzer.categorize_product(product)
        print(f"📦 {product} → Category: {category}, Factor: {factor}")