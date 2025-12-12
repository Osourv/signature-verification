"""
Unit tests for preprocessing module
"""
import unittest
import os
import numpy as np
import cv2
from pathlib import Path
from src.preprocess import SignaturePreprocessor
from src.utils import preprocess_signature, normalize_image


class TestPreprocessing(unittest.TestCase):
    """Test preprocessing functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = Path('test_data')
        self.test_dir.mkdir(exist_ok=True)
        
        # Create a dummy signature image
        dummy_img = np.ones((256, 256, 3), dtype=np.uint8) * 255
        # Draw a simple signature-like pattern
        cv2.line(dummy_img, (50, 150), (200, 100), (0, 0, 0), 3)
        cv2.line(dummy_img, (200, 100), (150, 200), (0, 0, 0), 3)
        
        self.test_image_path = self.test_dir / 'test_signature.png'
        cv2.imwrite(str(self.test_image_path), dummy_img)
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_image_loading(self):
        """Test image loading"""
        from src.utils import load_image
        img = load_image(str(self.test_image_path))
        self.assertIsNotNone(img)
        self.assertEqual(len(img.shape), 3)
    
    def test_preprocessing_pipeline(self):
        """Test complete preprocessing pipeline"""
        processed = preprocess_signature(str(self.test_image_path))
        
        # Check output shape
        self.assertEqual(processed.shape, (128, 128, 1))
        
        # Check value range
        self.assertTrue(np.all(processed >= 0) and np.all(processed <= 1))
    
    def test_normalization(self):
        """Test image normalization"""
        img = np.array([[0, 128], [255, 64]], dtype=np.uint8)
        normalized = normalize_image(img)
        
        self.assertAlmostEqual(normalized[0, 0], 0.0)
        self.assertAlmostEqual(normalized[0, 1], 128/255)
        self.assertAlmostEqual(normalized[1, 0], 1.0)


if __name__ == '__main__':
    unittest.main()
