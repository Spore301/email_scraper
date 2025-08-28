import re
import csv # Import the CSV module

def parse_emails_from_file(filepath='emails.txt'):
    """Reads the emails.txt file and splits it into individual email strings."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        emails = content.split('-------------------------------------------------')
        return [email.strip() for email in emails if email.strip()]
    except FileNotFoundError:
        print(f"Error: The file '{filepath}' was not found.")
        return []

def extract_email_details(email_text):
    """Extracts From, Subject, and Body from a single email string."""
    from_line = re.search(r'From: (.*)', email_text)
    subject_line = re.search(r'Subject: (.*)', email_text)
    body_match = re.search(r'\n\n(.*)', email_text, re.DOTALL)

    details = {
        'from': from_line.group(1).strip() if from_line else 'Unknown Sender',
        'subject': subject_line.group(1).strip() if subject_line else 'No Subject',
        'body': body_match.group(1).strip() if body_match else ''
    }
    return details

def classify_email_type(details):
    """Classifies email type based on keywords and sender patterns."""
    sender = details['from'].lower()
    subject = details['subject'].lower()
    body = details['body'].lower()
    full_text = subject + ' ' + body

    auto_gen_keywords = ['unsubscribe', 'notification', 'verify your email', 'alert', 'do not reply', 'newsletter']
    if any(keyword in full_text for keyword in auto_gen_keywords) or 'noreply@' in sender or 'support@' in sender:
        return 'Auto-generated'
    
    # TODO: Add your client domains here for better accuracy
    client_domains = ['clientcompany.com', 'partnercorp.org'] 
    client_keywords = ['invoice', 'proposal', 'quote', 'meeting request', 'project update']
    if any(domain in sender for domain in client_domains) or any(keyword in subject for keyword in client_keywords):
        return 'Client Email'

    return 'Human Conversation'

def classify_importance(details, email_type):
    """Classifies email importance based on keywords."""
    subject = details['subject'].lower()
    body = details['body'].lower()
    full_text = subject + ' ' + body
    
    if email_type == 'Auto-generated':
        return 'Low'
        
    high_importance_keywords = [
        'urgent', 'important', 'action required', 'asap', 
        'deadline', 'final notice', 'payment due', 'critical'
    ]
    if any(keyword in full_text for keyword in high_importance_keywords) or '?' in body:
        return 'High'
        
    return 'Medium'

def main():
    """Main function to parse, classify, and save email analysis to a CSV file."""
    all_emails_text = parse_emails_from_file()
    
    if not all_emails_text:
        return
        
    print(f"Analyzing {len(all_emails_text)} emails...")

    # *** NEW: Set up the CSV file to write to ***
    output_filename = 'analyzed_emails.csv'
    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        # Define the column headers
        fieldnames = ['From', 'Subject', 'Type', 'Importance']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        # Write the header row
        writer.writeheader()

        # Loop through emails and write a row for each one
        for email_text in all_emails_text:
            details = extract_email_details(email_text)
            email_type = classify_email_type(details)
            importance = classify_importance(details, email_type)
            
            # Write the classified data to the CSV file
            writer.writerow({
                'From': details['from'],
                'Subject': details['subject'],
                'Type': email_type,
                'Importance': importance
            })

    print(f"✅ Analysis complete. Results saved to '{output_filename}'")

if __name__ == '__main__':
    main()