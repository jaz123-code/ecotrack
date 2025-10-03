import unittest
import os
from app.services.receipt_analyzer import ReceiptAnalyzer

class TestReceiptAnalyzer(unittest.TestCase):
    
    def setUp(self):
        self.analyzer = ReceiptAnalyzer()
        self.test_image_path = 'tests/test_data/receipt.jpg'
    
    def test_image_preprocessing(self):
        """Test that image preprocessing works without errors"""
        if os.path.exists(self.test_image_path):
            processed = self.analyzer.preprocess_image(self.test_image_path)
            self.assertIsNotNone(processed)
    
    def test_product_categorization(self):
        """Test product categorization logic"""
        category, factor = self.analyzer.categorize_product("Organic Beef")
        self.assertEqual(category, 'meat')
        self.assertEqual(factor, 27.0)
        
        category, factor = self.analyzer.categorize_product("Fresh Apples")
        self.assertEqual(category, 'fruits')
        self.assertEqual(factor, 1.5)
    
    def test_emission_calculation(self):
        """Test carbon emission calculations"""
        test_data = {
            'products': ['Beef', 'Apples', 'Milk'],
            'prices': [15.99, 5.99, 3.99]
        }
        
        result = self.analyzer.calculate_carbon_footprint(test_data)
        self.assertIn('total_emissions', result)
        self.assertIn('product_details', result)
        self.assertIsInstance(result['total_emissions'], float)

if __name__ == '__main__':
    unittest.main()