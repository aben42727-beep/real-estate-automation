#!/usr/bin/env python3
"""
Batch Property Processor with Email Outreach
Process multiple properties and create outreach emails for each.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict

sys.path.insert(0, str(Path(__file__).parent / "src"))

from pipeline_connector import PipelineEmailConnector


def create_sample_properties():
    """Create multiple sample properties with agents."""
    return [
        {
            'property_id': '173117570',
            'title': '6 bedroom detached house for sale',
            'address': 'Lavender Gardens, Worsley, Manchester, M28',
            'price': '£1,200,000',
            'property_type': 'Detached House',
            'bedrooms': 6,
            'key_features': [
                'Six well-proportioned bedrooms',
                'Master bedroom with ensuite and dressing area',
                'Stunning open-plan kitchen/family room',
                'Bi-fold doors to garden',
                'Sought-after Worsley location',
            ],
            'agent': {
                'name': 'Briscombe Estate Agents',
                'email': 'worsley@briscombe.co.uk',
                'telephone': '0161 794 9777',
            },
        },
        {
            'property_id': 'PROP_002',
            'title': '5 bedroom semi-detached house for sale',
            'address': 'Didsbury Road, Manchester, M20',
            'price': '£850,000',
            'property_type': 'Semi-Detached House',
            'bedrooms': 5,
            'key_features': [
                'Five spacious bedrooms',
                'Large south-facing garden',
                'Modern kitchen/diner',
                'Driveway for 3 cars',
                'Close to excellent schools',
            ],
            'agent': {
                'name': 'JP & Brimelow',
                'email': 'didsbury@jpbrimelow.co.uk',
                'telephone': '0161 434 4777',
            },
        },
        {
            'property_id': 'PROP_003',
            'title': '4 bedroom detached bungalow for sale',
            'address': 'Bramhall Lane South, Bramhall, SK7',
            'price': '£975,000',
            'property_type': 'Detached Bungalow',
            'bedrooms': 4,
            'key_features': [
                'Rare single-storey living',
                'Large plot with mature gardens',
                'Double garage and ample parking',
                'Highly sought-after Bramhall location',
            ],
            'agent': {
                'name': 'Gascoigne Halman',
                'email': 'bramhall@gascoignehalman.co.uk',
                'telephone': '0161 439 5555',
            },
        },
    ]


def process_batch_with_outreach(
    properties: List[Dict],
    template_name: str = 'luxury_intro',
    show_previews: bool = True,
    auto_approve: bool = False  # Safety: default False
):
    """
    Process batch of properties and create outreach for each.
    
    Args:
        properties: List of property dicts
        template_name: Email template to use
        show_previews: Show email preview for each
        auto_approve: Auto-approve (use with caution)
        
    Returns:
        List of results
    """
    connector = PipelineEmailConnector()
    
    print("=" * 75)
    print("BATCH PROPERTY PROCESSOR WITH EMAIL OUTREACH")
    print("=" * 75)
    print()
    print(f"Processing {len(properties)} properties...")
    print(f"Template: {template_name}")
    print(f"Auto-approve: {auto_approve}")
    print()
    
    results = []
    
    for i, prop in enumerate(properties, 1):
        print(f"\n{'='*75}")
        print(f"PROPERTY {i}/{len(properties)}: {prop['property_id']}")
        print(f"{'='*75}")
        print(f"Address: {prop['address']}")
        print(f"Price: {prop['price']}")
        print(f"Agent: {prop['agent']['name']} <{prop['agent']['email']}>")
        
        # Create outreach
        result = connector.create_outreach_for_property(
            property_data=prop,
            template_name=template_name,
            tone='luxury'
        )
        
        if result:
            results.append(result)
            
            if show_previews:
                preview = connector.preview_email(prop['property_id'])
                if preview:
                    print(f"\n{'-'*75}")
                    print(f"SUBJECT: {preview['subject']}")
                    print(f"{'-'*75}")
                    # Show first 500 chars
                    body_preview = preview['body'][:500]
                    if len(preview['body']) > 500:
                        body_preview += "..."
                    print(body_preview)
                    print(f"{'-'*75}")
                    print(f"STATUS: {preview['status']}")
        else:
            print(f"[FAILED] Could not create email for {prop['property_id']}")
    
    # Summary
    print(f"\n\n{'='*75}")
    print("BATCH PROCESSING COMPLETE")
    print(f"{'='*75}")
    print(f"\nTotal processed: {len(properties)}")
    print(f"Emails created: {len(results)}")
    print(f"Pending approval: {len(results)}")
    print()
    
    # Generate report
    report = connector.generate_batch_report()
    print(report)
    
    return results


def show_pending_approvals():
    """Display all pending email approvals."""
    connector = PipelineEmailConnector()
    
    print("=" * 75)
    print("PENDING EMAIL APPROVALS")
    print("=" * 75)
    print()
    
    pending = connector.get_pending_outreach()
    
    if not pending:
        print("No pending emails awaiting approval.")
        print("All caught up!")
        return
    
    print(f"Found {len(pending)} emails pending approval:\n")
    
    for i, email in enumerate(pending, 1):
        print(f"{i}. Property: {email['property_id']}")
        print(f"   Email ID: {email['email_id']}")
        print(f"   To: {email['to_name']} <{email['to_email']}>")
        print(f"   Subject: {email['subject']}")
        print(f"   Status: {email['status']}")
        print()
    
    print("\nTo approve an email:")
    print("  1. Run dashboard: python -m email_automation.dashboard")
    print("  2. Or use: connector.approve_and_send('PROPERTY_ID')")
    print()


def approve_property_email(property_id: str, send_now: bool = False):
    """Approve (and optionally send) email for a property."""
    connector = PipelineEmailConnector()
    
    print(f"Approving email for property: {property_id}")
    
    preview = connector.preview_email(property_id)
    if preview:
        print(f"\nTo: {preview['to_name']} <{preview['to_email']}>")
        print(f"Subject: {preview['subject']}")
        print(f"\n{'-'*75}")
        print(preview['body'])
        print(f"{'-'*75}")
        print()
        
        confirm = input("Approve this email? (yes/no): ").lower()
        
        if confirm == 'yes':
            success = connector.approve_and_send(property_id, skip_send=not send_now)
            if success:
                if send_now:
                    print(f"[OK] Email approved and sent to {preview['to_email']}")
                else:
                    print(f"[OK] Email approved (ready to send)")
            else:
                print("[FAILED] Could not process email")
        else:
            print("Approval cancelled.")
    else:
        print(f"No email found for property {property_id}")


def show_sent_emails():
    """Display all sent emails."""
    connector = PipelineEmailConnector()
    
    print("=" * 75)
    print("SENT EMAILS")
    print("=" * 75)
    print()
    
    sent = connector.get_sent_outreach()
    
    if not sent:
        print("No emails sent yet.")
        return
    
    print(f"Total sent: {len(sent)}\n")
    
    for email in sent:
        print(f"Property: {email['property_id']}")
        print(f"  Agent: {email['agent_name']}")
        print(f"  Sent: {email['sent_at'][:10]}")
        print()


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Batch Property Email Processor')
    parser.add_argument('--batch', action='store_true', help='Process batch of sample properties')
    parser.add_argument('--pending', action='store_true', help='Show pending approvals')
    parser.add_argument('--sent', action='store_true', help='Show sent emails')
    parser.add_argument('--approve', type=str, help='Approve email for property ID')
    parser.add_argument('--send', type=str, help='Approve and send email for property ID')
    
    args = parser.parse_args()
    
    if args.batch:
        properties = create_sample_properties()
        process_batch_with_outreach(properties)
    elif args.pending:
        show_pending_approvals()
    elif args.sent:
        show_sent_emails()
    elif args.approve:
        approve_property_email(args.approve, send_now=False)
    elif args.send:
        approve_property_email(args.send, send_now=True)
    else:
        # Default: process single test property
        print("BWA Enterprise - Email Outreach Batch Processor")
        print()
        print("Usage:")
        print("  --batch     Process sample batch of properties")
        print("  --pending   Show emails awaiting approval")
        print("  --sent      Show sent emails")
        print("  --approve ID  Approve email for property ID")
        print("  --send ID     Approve and send email for property ID")
        print()
        print("Example:")
        print("  python batch_processor.py --batch")
        print("  python batch_processor.py --pending")
        print("  python batch_processor.py --approve 173117570")
