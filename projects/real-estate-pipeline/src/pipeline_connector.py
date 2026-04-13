"""
Pipeline Connector
Connects the real estate pipeline to the email automation system.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Import both systems
from email_automation import OutreachManager, OutreachRecipient
from email_automation.config import get_template


class PipelineEmailConnector:
    """
    Bridges property pipeline with email automation.
    Creates outreach emails for each processed property.
    """
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.email_manager = OutreachManager()
        
        # Track which properties have had emails created
        self.log_file = Path("data") / "email_outreach" / "property_email_log.json"
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def _load_log(self) -> Dict:
        """Load email creation log."""
        if self.log_file.exists():
            with open(self.log_file) as f:
                return json.load(f)
        return {}
    
    def _save_log(self, log: Dict):
        """Save email creation log."""
        with open(self.log_file, 'w') as f:
            json.dump(log, f, indent=2)
    
    def _extract_agent_from_property(self, property_data: Dict) -> Optional[Dict]:
        """Extract agent information from property data."""
        agent = property_data.get('agent', {})
        
        if not agent:
            return None
        
        return {
            'name': agent.get('name', ''),
            'email': agent.get('email', ''),
            'phone': agent.get('telephone', ''),
            'branch': agent.get('branch', ''),
        }
    
    def create_outreach_for_property(
        self,
        property_data: Dict,
        template_name: str = 'luxury_intro',
        tone: str = 'luxury'
    ) -> Optional[Dict]:
        """
        Create outreach email for a processed property.
        
        Args:
            property_data: Full property data from pipeline
            template_name: Which template to use
            tone: 'luxury', 'professional', 'casual', 'urgent'
            
        Returns:
            Dict with email_id and status, or None if failed
        """
        property_id = property_data.get('property_id')
        
        if not property_id:
            print("Error: Property missing property_id")
            return None
        
        # Check if already created
        log = self._load_log()
        if property_id in log:
            print(f"Email already created for {property_id}")
            return log[property_id]
        
        # Extract agent info
        agent = self._extract_agent_from_property(property_data)
        
        if not agent or not agent.get('email'):
            print(f"Warning: No agent email for {property_id}")
            print("Email not created - add agent email to property data")
            return None
        
        # Create recipient
        recipient = OutreachRecipient(
            email=agent['email'],
            name=agent['name'] or 'Estate Agent',
            role='agent',
            property_id=property_id,
            property_address=property_data.get('address', ''),
        )
        
        # Prepare enhanced property data with tone
        enhanced_data = self._enhance_property_data(property_data, tone)
        
        try:
            # Create email
            email = self.email_manager.create_outreach(
                property_data=enhanced_data,
                recipient=recipient,
                template_name=template_name,
                auto_approve=False  # REQUIRE APPROVAL
            )
            
            # Log creation
            log_entry = {
                'property_id': property_id,
                'email_id': email.email_id,
                'agent_email': agent['email'],
                'agent_name': agent['name'],
                'template': template_name,
                'tone': tone,
                'created_at': datetime.now().isoformat(),
                'status': email.status,
                'sent_at': None,
                'sent': False,
            }
            
            log[property_id] = log_entry
            self._save_log(log)
            
            print(f"[OK] Created outreach email: {email.email_id}")
            print(f"  To: {agent['name']} <{agent['email']}>")
            print(f"  Status: {email.status}")
            print(f"  Template: {template_name}")
            
            return log_entry
            
        except Exception as e:
            print(f"Error creating email: {e}")
            return None
    
    def _enhance_property_data(self, property_data: Dict, tone: str) -> Dict:
        """Enhance property data with tone-specific fields."""
        data = property_data.copy()
        
        # Format price based on tone
        price_raw = data.get('price', '')
        if tone == 'luxury':
            # Format as "£1.2 million" for luxury
            data['price'] = self._format_price_luxury(price_raw)
        
        # Enhance features list
        features = data.get('key_features', [])
        if features:
            data['features_bullet_list'] = '\n'.join(f"  • {f}" for f in features[:5])
        
        # Add location summary
        address = data.get('address', '')
        data['location'] = self._extract_location(address)
        
        # Add sender info (will be filled from config)
        data['sender_name'] = 'BWA Enterprise'
        data['sender_title'] = 'Property Investment Team'
        data['sender_contact'] = 'Email: enquiries@bwa-enterprise.co.uk'
        
        return data
    
    def _format_price_luxury(self, price: str) -> str:
        """Format price for luxury tone."""
        import re
        
        # Extract number
        match = re.search(r'[\d,]+', price)
        if match:
            num = int(match.group().replace(',', ''))
            if num >= 1000000:
                return f"£{num/1000000:.1f} million".rstrip('0').rstrip('.')
            else:
                return f"£{num:,}"
        return price
    
    def _extract_location(self, address: str) -> str:
        """Extract location from address."""
        parts = [p.strip() for p in address.split(',')]
        return parts[-2] if len(parts) >= 2 else parts[-1] if parts else address
    
    def preview_email(self, property_id: str) -> Optional[Dict]:
        """
        Preview the generated email for a property.
        
        Returns:
            Dict with subject, body, recipient info
        """
        log = self._load_log()
        
        if property_id not in log:
            print(f"No email found for {property_id}")
            return None
        
        email_id = log[property_id]['email_id']
        
        # Load from email manager
        email = self.email_manager._load_email(email_id)
        
        if not email:
            print(f"Email {email_id} not found in queue")
            return None
        
        return {
            'email_id': email_id,
            'property_id': property_id,
            'to_name': email.recipient.name,
            'to_email': email.recipient.email,
            'subject': email.subject,
            'body': email.body,
            'status': email.status,
            'template': email.template_name,
        }
    
    def approve_and_send(self, property_id: str, skip_send: bool = False) -> bool:
        """
        Approve and optionally send email for a property.
        
        Args:
            property_id: Property to approve
            skip_send: If True, only approve but don't send
            
        Returns:
            True if successful
        """
        log = self._load_log()
        
        if property_id not in log:
            print(f"No email found for {property_id}")
            return False
        
        email_id = log[property_id]['email_id']
        
        # Approve
        if not self.email_manager.approve_email(email_id):
            print("Failed to approve email")
            return False
        
        print(f"[OK] Email {email_id} approved")
        
        if skip_send:
            print("  (Send skipped - email ready to send)")
            return True
        
        # Send
        if self.email_manager.send_email(email_id):
            # Update log
            log[property_id]['status'] = 'sent'
            log[property_id]['sent_at'] = datetime.now().isoformat()
            log[property_id]['sent'] = True
            self._save_log(log)
            
            print(f"[OK] Email sent to {log[property_id]['agent_email']}")
            return True
        else:
            print("[FAILED] Email not sent")
            return False
    
    def get_pending_outreach(self) -> List[Dict]:
        """Get all pending outreach emails."""
        log = self._load_log()
        
        pending = []
        for prop_id, entry in log.items():
            if entry['status'] == 'pending_approval':
                # Get full email details
                preview = self.preview_email(prop_id)
                if preview:
                    pending.append(preview)
        
        return pending
    
    def get_sent_outreach(self) -> List[Dict]:
        """Get all sent outreach emails."""
        log = self._load_log()
        
        sent = []
        for prop_id, entry in log.items():
            if entry.get('sent', False):
                sent.append(entry)
        
        return sent
    
    def generate_batch_report(self) -> str:
        """Generate report of all email activity."""
        log = self._load_log()
        
        total = len(log)
        pending = sum(1 for e in log.values() if e['status'] == 'pending_approval')
        sent = sum(1 for e in log.values() if e.get('sent', False))
        
        report = f"""
BWA ENTERPRISE - EMAIL OUTREACH REPORT
{'='*60}

Total Properties: {total}
Pending Approval: {pending}
Sent:             {sent}

PENDING EMAILS:
{'-'*60}
"""
        
        for prop_id, entry in log.items():
            if entry['status'] == 'pending_approval':
                report += f"\nProperty: {prop_id}\n"
                report += f"  Agent: {entry['agent_name']} <{entry['agent_email']}>\n"
                report += f"  Created: {entry['created_at'][:10]}\n"
                report += f"  Template: {entry['template']}\n"
        
        if pending == 0:
            report += "\nNo pending emails.\n"
        
        report += f"\n{'='*60}\n"
        
        # Save report
        report_file = self.log_file.parent / f"report_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(report_file, 'w') as f:
            f.write(report)
        
        return report


def process_property_with_outreach(
    property_data: Dict,
    template_name: str = 'luxury_intro',
    tone: str = 'luxury',
    show_preview: bool = True
) -> Dict:
    """
    Convenience function: Process a property and create outreach.
    
    Args:
        property_data: Property from pipeline
        template_name: Email template to use
        tone: Tone of outreach
        show_preview: Show email preview
        
    Returns:
        Dict with status and email details
    """
    connector = PipelineEmailConnector()
    
    # Create outreach
    result = connector.create_outreach_for_property(
        property_data=property_data,
        template_name=template_name,
        tone=tone
    )
    
    if result and show_preview:
        # Show preview
        preview = connector.preview_email(property_data['property_id'])
        
        print("\n" + "="*70)
        print("EMAIL PREVIEW")
        print("="*70)
        print(f"\nTo: {preview['to_name']} <{preview['to_email']}>")
        print(f"Subject: {preview['subject']}")
        print(f"\n{'-'*70}")
        print(preview['body'])
        print("-"*70)
        print(f"\nStatus: {preview['status']}")
        print(f"Template: {preview['template']}")
        print(f"\nThis email is queued for approval.")
        print(f"Run dashboard to approve: python -m email_automation.dashboard")
    
    return result or {}


if __name__ == '__main__':
    print("Pipeline Email Connector")
    print("Import and use in your pipeline workflow")
