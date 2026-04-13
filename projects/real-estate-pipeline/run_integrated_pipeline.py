#!/usr/bin/env python3
"""
Integrated Pipeline with Email Outreach
Processes property and automatically creates outreach email.
"""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent / "src"))

from generators.script_generator import ScriptGenerator
from extractors.property_parser import PropertyParser
from pipeline_connector import PipelineEmailConnector, process_property_with_outreach


def create_sample_property_with_agent():
    """Create sample property with agent details."""
    return {
        'property_id': '173117570',
        'source': 'rightmove',
        'source_url': 'https://www.rightmove.co.uk/properties/173117570',
        'scraped_at': datetime.now().isoformat(),
        'title': '6 bedroom detached house for sale',
        'address': 'Lavender Gardens, Worsley, Manchester, M28',
        'price': '£1,200,000',
        'description': '''
            An impressive six-bedroom detached family residence situated within the highly 
            sought-after Worsley area. This stunning property offers exceptionally spacious 
            accommodation arranged over two floors, perfect for modern family living.
            
            The ground floor features an elegant entrance hallway leading to three 
            reception rooms, including a formal lounge with bay window and feature fireplace, 
            a separate dining room, and a versatile study/family room. The heart of the home 
            is the stunning open-plan kitchen/family room with high-specification fittings, 
            island unit, and bi-fold doors opening onto the private rear garden.
            
            The first floor comprises six well-proportioned bedrooms, with the master suite 
            benefitting from a luxurious ensuite bathroom and dressing area.
            
            Externally, the property sits on a generous plot with mature landscaped gardens.
        ''',
        'property_type': 'Detached House',
        'bedrooms': 6,
        'bathrooms': 3,
        'images': [
            'https://media.rightmove.co.uk/173117570/exterior_front.jpg',
            'https://media.rightmove.co.uk/173117570/kitchen_family.jpg',
            'https://media.rightmove.co.uk/173117570/bedroom_master.jpg',
            'https://media.rightmove.co.uk/173117570/garden_rear.jpg',
        ],
        'key_features': [
            'Six well-proportioned bedrooms',
            'Master bedroom with ensuite and dressing area',
            'Three reception rooms',
            'Stunning open-plan kitchen/family room',
            'High-specification kitchen with island unit',
            'Bi-fold doors to garden',
            'Mature landscaped gardens',
            'Sought-after Worsley location',
        ],
        'agent': {
            'name': 'Briscombe Estate Agents',
            'email': 'worsley@briscombe.co.uk',  # KEY: Agent email for outreach
            'telephone': '0161 794 9777',
            'branch': 'Worsley Village',
        },
        'floor_area': '3,200 sq ft',
        'floor_area_unit': 'sqft',
    }


def run_integrated_pipeline():
    """Run full pipeline with email outreach."""
    
    print("=" * 75)
    print("BWA ENTERPRISE - INTEGRATED PIPELINE WITH EMAIL")
    print("=" * 75)
    print()
    
    # Step 1: Get property data
    print("STEP 1: LOAD PROPERTY DATA")
    print("-" * 75)
    
    property_data = create_sample_property_with_agent()
    
    print(f"Property ID: {property_data['property_id']}")
    print(f"Address: {property_data['address']}")
    print(f"Price: {property_data['price']}")
    print(f"Agent: {property_data['agent']['name']}")
    print(f"Agent Email: {property_data['agent']['email']}")
    print()
    
    # Step 2: Parse and Generate Script
    print("STEP 2: GENERATE VIDEO SCRIPT")
    print("-" * 75)
    
    parser = PropertyParser()
    parsed = parser.parse(property_data)
    
    generator = ScriptGenerator()
    script_result = generator.generate_script(property_data, tone='luxury')
    
    print(f"[OK] Script generated ({script_result['estimated_duration']}s)")
    print(f"  Scenes: {len(script_result['scenes'])}")
    
    # Save outputs
    paths = generator.save_outputs(script_result, property_data['property_id'])
    print(f"  Saved to: {paths['complete']}")
    print()
    
    # Step 3: Create Email Outreach
    print("STEP 3: CREATE EMAIL OUTREACH")
    print("-" * 75)
    
    # Use the connector to create outreach
    connector = PipelineEmailConnector()
    
    email_result = connector.create_outreach_for_property(
        property_data=property_data,
        template_name='luxury_intro',
        tone='luxury'
    )
    
    if email_result:
        print(f"[OK] Email created: {email_result['email_id']}")
        print(f"  Status: {email_result['status']}")
        print()
        
        # Step 4: Show Email Preview
        print("STEP 4: EMAIL PREVIEW")
        print("-" * 75)
        
        preview = connector.preview_email(property_data['property_id'])
        
        print(f"\nTo: {preview['to_name']}")
        print(f"Email: {preview['to_email']}")
        print(f"\nSubject: {preview['subject']}")
        print(f"\n{'='*75}")
        print(preview['body'])
        print(f"{'='*75}")
        print()
        print(f"Status: {preview['status']}")
        print(f"Template: {preview['template']}")
        print()
        
        # Step 5: Summary
        print("=" * 75)
        print("PIPELINE COMPLETE - NEXT STEPS")
        print("=" * 75)
        print()
        print("Generated:")
        print("  1. Video script (60s luxury tone)")
        print("  2. Scene-by-scene plan")
        print("  3. Voiceover text")
        print("  4. Email outreach (queued for approval)")
        print()
        print("To approve and send email:")
        print("  Option A: Run dashboard")
        print("    python -m email_automation.dashboard")
        print()
        print("  Option B: Command line")
        print(f"    connector.approve_and_send('{property_data['property_id']}')")
        print()
        print("Files created:")
        for name, path in paths.items():
            print(f"  - {name}: {path}")
        print(f"  - Email log: data/email_outreach/property_email_log.json")
        print()
        
        return {
            'property': property_data,
            'script': script_result,
            'email': email_result,
        }
    else:
        print("[FAILED] Could not create email outreach")
        print("  Ensure agent email is in property data")
        return None


if __name__ == '__main__':
    result = run_integrated_pipeline()
    
    if result:
        print("\nReady for approval!")
        print("\nRun: python -m email_automation.dashboard")
