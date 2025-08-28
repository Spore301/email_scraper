import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# The SCOPES define the level of access you are requesting.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_email_body(payload):
    """
    This function recursively searches the email's payload to find the
    plain text body of the message.
    """
    if "parts" in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                data = part['body']['data']
                return base64.urlsafe_b64decode(data).decode('utf-8')
    elif payload['mimeType'] == 'text/plain':
        data = payload['body']['data']
        return base64.urlsafe_b64decode(data).decode('utf-8')
    return "" # Return empty string if no plain text part is found

def main():
    """
    Connects to the Gmail API, fetches ALL important emails, and saves them to a file.
    """
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('gmail', 'v1', credentials=creds)
        
        all_messages = []
        request = service.users().messages().list(userId='me', q="category:primary")
        
        print("Fetching email list...")
        while request is not None:
            response = request.execute()
            messages = response.get('messages', [])
            all_messages.extend(messages)
            request = service.users().messages().list_next(previous_request=request, previous_response=response)

        if not all_messages:
            print("No important emails found.")
            return

        with open('emails.txt', 'w', encoding='utf-8') as f:
            total_emails = len(all_messages)
            print(f"Found {total_emails} total emails. Starting scrape...")
            
            # *** NEW: Initialize a counter for real-time updates ***
            emails_processed = 0

            for message in all_messages:
                msg = service.users().messages().get(userId='me', id=message['id']).execute()
                
                headers = msg['payload']['headers']
                
                subject = next((header['value'] for header in headers if header['name'].lower() == 'subject'), 'No Subject')
                sender = next((header['value'] for header in headers if header['name'].lower() == 'from'), 'Unknown Sender')
                date = next((header['value'] for header in headers if header['name'].lower() == 'date'), 'Unknown Date')

                body = get_email_body(msg['payload'])

                f.write('-------------------------------------------------\n')
                f.write(f'From: {sender}\n')
                f.write(f'Date: {date}\n')
                f.write(f'Subject: {subject}\n\n')
                f.write(body)
                f.write('\n-------------------------------------------------\n\n')

                # *** NEW: Increment counter and print real-time status ***
                emails_processed += 1
                print(f'\rScraping... {emails_processed}/{total_emails} emails written.', end='')
            
            # Print a final completion message on a new line
            print("\n✅ Successfully saved all emails to emails.txt")

    except HttpError as error:
        print(f'An error occurred: {error}')

if __name__ == '__main__':
    main()