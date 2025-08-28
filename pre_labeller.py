import re
import csv

# --- Add keywords to improve the initial guesses ---
CLIENT_KEYWORDS = ['invoice', 'proposal', 'quote', 'meeting request', 'project update']
HIGH_IMPORTANCE_KEYWORDS = ['urgent', 'important', 'action required', 'asap', 'deadline', 'payment due']
AUTO_GEN_KEYWORDS = ['unsubscribe', 'notification', 'verify your email', 'alert', 'do not reply', 'newsletter']

def parse_emails_from_file(filepath='emails.txt'):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        emails = content.split('-------------------------------------------------')
        return [email.strip() for email in emails if email.strip()]
    except FileNotFoundError:
        print(f"Error: The file '{filepath}' was not found.")
        return []

def extract_email_details(email_text):
    from_line = re.search(r'From: (.*)', email_text)
    subject_line = re.search(r'Subject: (.*)', email_text)
    body_match = re.search(r'\n\n(.*)', email_text, re.DOTALL)
    
    full_text = (subject_line.group(1).strip() if subject_line else '') + ' ' + (body_match.group(1).strip() if body_match else '')
    
    return {
        'from': from_line.group(1).strip() if from_line else 'Unknown Sender',
        'subject': subject_line.group(1).strip() if subject_line else 'No Subject',
        'text': full_text.strip()
    }

def get_preliminary_labels(details):
    sender = details['from'].lower()
    subject = details['subject'].lower()
    full_text = details['text'].lower()
    
    # Type classification
    if any(keyword in full_text for keyword in AUTO_GEN_KEYWORDS) or 'noreply@' in sender:
        email_type = 'Auto'
    elif any(keyword in subject for keyword in CLIENT_KEYWORDS):
        email_type = 'Client'
    else:
        email_type = 'Human'

    # Importance classification
    if email_type == 'Auto':
        importance = 'Low'
    elif any(keyword in full_text for keyword in HIGH_IMPORTANCE_KEYWORDS) or '?' in details['text']:
        importance = 'High'
    else:
        importance = 'Medium'
        
    return importance, email_type

def main():
    all_emails_text = parse_emails_from_file()
    if not all_emails_text:
        return

    print(f"Starting pre-labeling process for {len(all_emails_text)} emails...")
    
    output_filename = 'labeled_emails.csv'
    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['text', 'importance', 'type']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for email_text in all_emails_text:
            details = extract_email_details(email_text)
            importance, email_type = get_preliminary_labels(details)
            writer.writerow({
                'text': details['text'],
                'importance': importance,
                'type': email_type
            })
            
    print(f"✅ Pre-labeling complete. Your starting training file '{output_filename}' has been created.")
    print("Next step: Manually correct some of the labels in the CSV.")

if __name__ == '__main__':
    main()