import re
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report

def parse_emails_from_file(filepath='emails.txt'):
    """Reads the emails.txt file and returns a list of dictionaries with email details."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: The file '{filepath}' was not found.")
        return []

    email_texts = content.split('-------------------------------------------------')
    email_details_list = []
    for text in email_texts:
        if text.strip():
            from_line = re.search(r'From: (.*)', text)
            subject_line = re.search(r'Subject: (.*)', text)
            body_match = re.search(r'\n\n(.*)', text, re.DOTALL)
            
            full_text = (subject_line.group(1).strip() if subject_line else '') + ' ' + (body_match.group(1).strip() if body_match else '')
            
            email_details_list.append({
                'from': from_line.group(1).strip() if from_line else 'Unknown Sender',
                'subject': subject_line.group(1).strip() if subject_line else 'No Subject',
                'text': full_text.strip()
            })
    return email_details_list

def main():
    # 1. Load your manually labeled data
    try:
        labeled_data = pd.read_csv('labeled_emails.csv')
    except FileNotFoundError:
        print("Error: 'labeled_emails.csv' not found. Please create and label it first.")
        return

    # Ensure there's enough data to train
    if len(labeled_data) < 10:
        print("Error: You need at least 10 labeled emails in 'labeled_emails.csv' to train the model.")
        return

    # 2. Train a model for 'Importance'
    print("Training 'Importance' classifier...")
    importance_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer()),
        ('clf', MultinomialNB()),
    ])
    importance_pipeline.fit(labeled_data['text'], labeled_data['importance'])

    # 3. Train a model for 'Type'
    print("Training 'Type' classifier...")
    type_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer()),
        ('clf', MultinomialNB()),
    ])
    type_pipeline.fit(labeled_data['text'], labeled_data['type'])
    
    # 4. Load all the emails you want to classify
    all_emails = parse_emails_from_file('emails.txt')
    if not all_emails:
        return
        
    all_email_texts = [email['text'] for email in all_emails]

    # 5. Make predictions on all emails
    print(f"\nMaking predictions on {len(all_emails)} emails...")
    predicted_importances = importance_pipeline.predict(all_email_texts)
    predicted_types = type_pipeline.predict(all_email_texts)

    # 6. Save the results to a new CSV
    output_filename = 'ml_predicted_emails.csv'
    results_df = pd.DataFrame(all_emails)
    results_df['predicted_importance'] = predicted_importances
    results_df['predicted_type'] = predicted_types
    
    # Reorder columns for clarity
    results_df = results_df[['from', 'subject', 'predicted_importance', 'predicted_type', 'text']]
    results_df.to_csv(output_filename, index=False)

    print(f"✅ Analysis complete! Predictions saved to '{output_filename}'")

if __name__ == '__main__':
    main()