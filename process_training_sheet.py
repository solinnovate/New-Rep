#!/usr/bin/env python3
"""
Training Sheet Processor
Transforms Google Sheet data according to specifications for activity types, activities, and beneficiaries.
"""

import pandas as pd
import re
from datetime import datetime
import logging
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TrainingSheetProcessor:
    def __init__(self, input_file: str, output_file: str):
        self.input_file = input_file
        self.output_file = output_file
        self.excel_file = None
        self.source_tabs = ['Trainings 2020', 'Trainings 2021', 'Trainings 2022', 'Trainings 2023', 'Trainings 2024']
        self.reference_tabs = ['farmers', 'farmer_groups', 'locations']
        self.target_tabs = ['target_activitytypes', 'target_activities', 'target_activitybeneficiary']
        
        # Data storage
        self.activity_types = {}
        self.activities = []
        self.beneficiaries = []
        self.farmer_groups = {}
        self.farmers = {}
        self.locations = {}
        
        # Counter for unique codes
        self.activity_counter = 1
        
    def load_excel_file(self):
        """Load the Excel file and read all sheets."""
        try:
            self.excel_file = pd.ExcelFile(self.input_file)
            logger.info(f"Successfully loaded {self.input_file}")
            logger.info(f"Available sheets: {self.excel_file.sheet_names}")
        except Exception as e:
            logger.error(f"Error loading Excel file: {e}")
            raise
    
    def load_reference_data(self):
        """Load reference data from specified tabs."""
        try:
            # Load farmer groups
            if 'farmer_groups' in self.excel_file.sheet_names:
                df_farmer_groups = pd.read_excel(self.input_file, sheet_name='farmer_groups')
                for _, row in df_farmer_groups.iterrows():
                    if pd.notna(row.get('location', '')) and pd.notna(row.get('farmergroup', '')):
                        self.farmer_groups[str(row['location']).strip()] = str(row['farmergroup']).strip()
                logger.info(f"Loaded {len(self.farmer_groups)} farmer group mappings")
            
            # Load farmers
            if 'farmers' in self.excel_file.sheet_names:
                df_farmers = pd.read_excel(self.input_file, sheet_name='farmers')
                for _, row in df_farmers.iterrows():
                    if pd.notna(row.get('farmercode', '')) and pd.notna(row.get('farmergroup', '')):
                        self.farmers[str(row['farmercode']).strip()] = str(row['farmergroup']).strip()
                logger.info(f"Loaded {len(self.farmers)} farmer mappings")
                
        except Exception as e:
            logger.error(f"Error loading reference data: {e}")
            raise
    
    def generate_activity_code(self, topic: str) -> str:
        """Generate a unique activity code from the topic name."""
        # Clean the topic name
        clean_topic = re.sub(r'[^a-zA-Z\s]', '', topic).strip()
        
        # Take first letters of each word, limit to 8 characters
        words = clean_topic.split()
        if len(words) == 1:
            code = clean_topic[:8].upper()
        else:
            code = ''.join(word[0] for word in words if word).upper()[:8]
        
        # Ensure uniqueness
        base_code = code
        counter = 1
        while code in self.activity_types:
            code = f"{base_code}{counter}"
            counter += 1
        
        return code
    
    def parse_date(self, date_str: str) -> str:
        """Parse and format date string."""
        if pd.isna(date_str) or str(date_str).strip() == '':
            return ''
        
        try:
            # Try to parse the date
            if isinstance(date_str, str):
                # Handle common date formats
                date_str = str(date_str).strip()
                if '/' in date_str:
                    # Try different date formats
                    for fmt in ['%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d']:
                        try:
                            dt = datetime.strptime(date_str, fmt)
                            return dt.strftime('%Y-%m-%d')
                        except ValueError:
                            continue
                elif '-' in date_str:
                    # Try ISO format
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    return dt.strftime('%Y-%m-%d')
            
            # If it's already a datetime object
            if hasattr(date_str, 'strftime'):
                return date_str.strftime('%Y-%m-%d')
                
        except Exception as e:
            logger.warning(f"Could not parse date '{date_str}': {e}")
        
        return str(date_str)
    
    def extract_first_value(self, cell_value) -> str:
        """Extract first value from a cell that might contain multiple values separated by commas."""
        if pd.isna(cell_value):
            return ''
        
        value = str(cell_value).strip()
        if ',' in value:
            return value.split(',')[0].strip()
        return value
    
    def process_training_column(self, df: pd.DataFrame, column_name: str, sheet_name: str):
        """Process a single training column from a source tab."""
        logger.info(f"Processing column '{column_name}' from '{sheet_name}'")
        
        # Check if summary total is 0
        summary_row = None
        for idx, row in df.iterrows():
            if 'summary' in str(row.iloc[0]).lower() or 'total' in str(row.iloc[0]).lower():
                summary_row = row
                break
        
        if summary_row is not None:
            try:
                summary_value = summary_row[column_name]
                if pd.notna(summary_value) and str(summary_value).isdigit():
                    if int(summary_value) == 0:
                        logger.info(f"Skipping column '{column_name}' - summary total is 0")
                        return
            except (ValueError, TypeError):
                pass
        
        # Find training topic, instructor, date, location
        topic = None
        instructor = None
        date = None
        location = None
        
        # Look for these fields in the column
        for idx, row in df.iterrows():
            row_text = str(row.iloc[0]).lower()
            
            if 'topic' in row_text and topic is None:
                topic = self.extract_first_value(row[column_name])
            elif 'instructor' in row_text and instructor is None:
                instructor = self.extract_first_value(row[column_name])
            elif 'date' in row_text and date is None:
                date = self.parse_date(row[column_name])
            elif 'location' in row_text and location is None:
                location = self.extract_first_value(row[column_name])
        
        if not topic:
            logger.warning(f"No topic found in column '{column_name}' from '{sheet_name}'")
            return
        
        # Create or get activity type
        if topic not in self.activity_types:
            code = self.generate_activity_code(topic)
            self.activity_types[topic] = {
                'code': code,
                'name': topic,
                'prefix_skip': self.activity_counter
            }
            self.activity_counter += 1
            logger.info(f"Created new activity type: {topic} -> {code}")
        
        # Create activity record
        activity_code = f"{self.activity_types[topic]['code']}_{self.activity_types[topic]['prefix_skip']}"
        
        # Process locations and create activity rows
        locations = [loc.strip() for loc in location.split(',')] if location and ',' in location else [location] if location else ['']
        
        for loc in locations:
            if loc:
                activity_record = {
                    'activityTypeCode': self.activity_types[topic]['code'],
                    'date': date,
                    'operator': instructor,
                    'location': loc,
                    'shortCode': activity_code,
                    'prefix_skip': self.activity_types[topic]['prefix_skip']
                }
                self.activities.append(activity_record)
                
                # Process beneficiaries for this activity
                self.process_beneficiaries(df, column_name, activity_code, loc)
    
    def process_beneficiaries(self, df: pd.DataFrame, column_name: str, activity_code: str, location: str):
        """Process beneficiaries for a specific activity."""
        # Find rows with 'P' (participant) in the column
        for idx, row in df.iterrows():
            cell_value = row[column_name]
            if pd.notna(cell_value) and str(cell_value).strip().upper() == 'P':
                # Get farmer code from the first column
                farmer_code = str(row.iloc[0]).strip()
                if farmer_code and farmer_code != 'nan':
                    # Look up farmer group
                    farmer_group = self.farmers.get(farmer_code, '')
                    
                    # Also check if location matches any farmer group
                    location_group = self.farmer_groups.get(location, '')
                    
                    # Combine farmer groups
                    all_groups = []
                    if farmer_group:
                        all_groups.append(farmer_group)
                    if location_group and location_group not in all_groups:
                        all_groups.append(location_group)
                    
                    beneficiary_record = {
                        'activityCode': activity_code,
                        'beneficiaryCode': farmer_code,
                        'farmergroupCode': ';'.join(all_groups) if all_groups else '',
                        'shortCode': f"{activity_code}_{farmer_code}"
                    }
                    self.beneficiaries.append(beneficiary_record)
    
    def process_source_tabs(self):
        """Process all source training tabs."""
        for tab_name in self.source_tabs:
            if tab_name in self.excel_file.sheet_names:
                logger.info(f"Processing source tab: {tab_name}")
                df = pd.read_excel(self.input_file, sheet_name=tab_name)
                
                # Process each column (skip the first column which contains row labels)
                for col in df.columns[1:]:
                    if pd.notna(col) and str(col).strip() != '':
                        self.process_training_column(df, col, tab_name)
            else:
                logger.warning(f"Source tab '{tab_name}' not found")
    
    def create_output_dataframes(self):
        """Create the output dataframes for target tabs."""
        # Create target_activitytypes dataframe
        activity_types_data = []
        for topic, data in self.activity_types.items():
            activity_types_data.append({
                'name': data['name'],
                'code': data['code'],
                'prefix_skip': data['prefix_skip']
            })
        
        df_activity_types = pd.DataFrame(activity_types_data)
        
        # Create target_activities dataframe
        df_activities = pd.DataFrame(self.activities)
        
        # Create target_activitybeneficiary dataframe
        df_beneficiaries = pd.DataFrame(self.beneficiaries)
        
        return {
            'target_activitytypes': df_activity_types,
            'target_activities': df_activities,
            'target_activitybeneficiary': df_beneficiaries
        }
    
    def save_output(self, output_data: Dict[str, pd.DataFrame]):
        """Save the processed data to a new Excel file."""
        try:
            with pd.ExcelWriter(self.output_file, engine='openpyxl') as writer:
                for tab_name, df in output_data.items():
                    df.to_excel(writer, sheet_name=tab_name, index=False)
                    logger.info(f"Saved {tab_name} with {len(df)} rows")
            
            logger.info(f"Successfully saved output to {self.output_file}")
        except Exception as e:
            logger.error(f"Error saving output file: {e}")
            raise
    
    def run(self):
        """Run the complete processing pipeline."""
        logger.info("Starting training sheet processing...")
        
        try:
            # Load the Excel file
            self.load_excel_file()
            
            # Load reference data
            self.load_reference_data()
            
            # Process source tabs
            self.process_source_tabs()
            
            # Create output dataframes
            output_data = self.create_output_dataframes()
            
            # Save output
            self.save_output(output_data)
            
            # Print summary
            logger.info("Processing completed successfully!")
            logger.info(f"Activity types created: {len(self.activity_types)}")
            logger.info(f"Activities created: {len(self.activities)}")
            logger.info(f"Beneficiaries created: {len(self.beneficiaries)}")
            
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            raise

def main():
    """Main function to run the processor."""
    input_file = input("Enter the path to your input Excel file: ").strip()
    output_file = "processed_sheet.xlsx"
    
    if not input_file:
        print("No input file specified. Exiting.")
        return
    
    try:
        processor = TrainingSheetProcessor(input_file, output_file)
        processor.run()
        print(f"\nProcessing completed! Output saved to: {output_file}")
        
        # Show preview of results
        print("\nPreview of results:")
        print("=" * 50)
        
        # Load and show preview of each output tab
        with pd.ExcelFile(output_file) as xl:
            for sheet_name in xl.sheet_names:
                df = pd.read_excel(output_file, sheet_name=sheet_name)
                print(f"\n{sheet_name} ({len(df)} rows):")
                print(df.head())
                print("-" * 30)
                
    except Exception as e:
        print(f"Error: {e}")
        logger.error(f"Main execution failed: {e}")

if __name__ == "__main__":
    main()
