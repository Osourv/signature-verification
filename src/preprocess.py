"""
Signature Image Preprocessing Module
Handles loading, preprocessing, and saving signature images
"""
import os
import cv2
import numpy as np
import pandas as pd
from pathlib import Path
from utils import (
    preprocess_signature, 
    create_directories_if_not_exist
)


class SignaturePreprocessor:
    """Handles preprocessing of signature images"""
    
    def __init__(self, raw_data_path, output_path, csv_path):
        self.raw_data_path = raw_data_path
        self.output_path = output_path
        self.csv_path = csv_path
        self.image_metadata = []
        
        # Create output directories
        create_directories_if_not_exist(output_path)
        create_directories_if_not_exist(csv_path)
    
    def process_all_signatures(self):
        """Process all signatures from raw data folder"""
        print(f"Starting preprocessing from: {self.raw_data_path}")
        
        # Check if raw data directory exists
        if not os.path.exists(self.raw_data_path):
            print(f"Warning: Raw data path does not exist: {self.raw_data_path}")
            print(f"Creating sample directory structure...")
            create_directories_if_not_exist(self.raw_data_path)
            return
        
        # Iterate through signer directories
        for signer_id in os.listdir(self.raw_data_path):
            signer_path = os.path.join(self.raw_data_path, signer_id)
            
            if not os.path.isdir(signer_path):
                continue
            
            print(f"\nProcessing signer: {signer_id}")
            
            # Create output directory for this signer
            signer_output_dir = os.path.join(self.output_path, signer_id)
            create_directories_if_not_exist(signer_output_dir)
            
            # Process each signature image
            for filename in os.listdir(signer_path):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                    image_path = os.path.join(signer_path, filename)
                    self.process_single_image(image_path, signer_id, signer_output_dir, filename)
        
        print(f"\nTotal images processed: {len(self.image_metadata)}")
        self.save_metadata_csv()
    
    def process_single_image(self, image_path, signer_id, output_dir, filename):
        """Process a single signature image"""
        try:
            # Preprocess image
            processed_img = preprocess_signature(image_path)
            
            # Save processed image
            output_filename = f"{Path(filename).stem}_processed.png"
            output_path = os.path.join(output_dir, output_filename)
            
            # Convert back to uint8 for saving
            img_to_save = (processed_img * 255).astype(np.uint8)
            cv2.imwrite(output_path, img_to_save)
            
            # Determine label (0 for genuine, 1 for forged - based on filename convention)
            label = 0 if 'genuine' in filename.lower() else 1 if 'forged' in filename.lower() else 0
            
            # Store metadata
            self.image_metadata.append({
                'path': output_path,
                'filename': output_filename,
                'signer_id': signer_id,
                'label': label,
                'original_file': filename
            })
            
            print(f"  ✓ Processed: {filename}")
            
        except Exception as e:
            print(f"  ✗ Error processing {filename}: {str(e)}")
    
    def save_metadata_csv(self):
        """Save metadata to CSV file"""
        if not self.image_metadata:
            print("No images to save metadata for")
            return
        
        df = pd.DataFrame(self.image_metadata)
        csv_file_path = os.path.join(self.csv_path, 'signature_metadata.csv')
        df.to_csv(csv_file_path, index=False)
        print(f"\nMetadata saved to: {csv_file_path}")
        print(f"\nDataset Summary:")
        print(f"Total samples: {len(df)}")
        print(f"Unique signers: {df['signer_id'].nunique()}")
        print(f"Label distribution:\n{df['label'].value_counts()}")
        
        return df


def main():
    """Main function to run preprocessing"""
    # Define paths
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_data_path = os.path.join(base_path, 'data', 'raw')
    output_path = os.path.join(base_path, 'data', 'preprocessed')
    csv_path = os.path.join(base_path, 'data', 'csv')
    
    # Initialize preprocessor
    preprocessor = SignaturePreprocessor(raw_data_path, output_path, csv_path)
    
    # Process all signatures
    preprocessor.process_all_signatures()


if __name__ == "__main__":
    main()
