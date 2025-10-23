import re
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from transformers import pipeline
import torch

# Initialize the classifier
aspect_classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",
    device=-1,
    framework="pt",
    batch_size=32
)

# Templates and labels
MAIN_TEMPLATE = "This text discusses aspects related to {} service operations."
SUB_TEMPLATE = "The specific service component mentioned here is {}."
SENTIMENT_TEMPLATE = "The customer's sentiment regarding this experience is {}."

sentiment_labels = [
    "Highly Dissatisfied", "Mildly Dissatisfied",
    "Neutral", "Mildly Satisfied", "Highly Satisfied"
]
sentiment_score_map = {label: i + 1 for i, label in enumerate(sentiment_labels)}

# Categories will be populated from database
categories = {}

def validate_input(text, labels):
    """Ensure inputs are valid before classification"""
    if not text or not isinstance(text, str):
        raise ValueError("Input text must be a non-empty string")
    if not labels or not isinstance(labels, list):
        raise ValueError("Labels must be a non-empty list")
    return True

def split_clauses(text):
    """Improved clause splitting for sentiment analysis."""
    if not text or not isinstance(text, str):
        return []

    conjunctions = r'\b(also|and|but|or|because|so|however)\b'
    initial_splits = re.split(r'[.;]', text)
    clauses = []

    for split in initial_splits:
        if not split.strip():
            continue
        sub_clauses = re.split(conjunctions, split)
        current_clause = ""

        for i, sub in enumerate(sub_clauses):
            sub = sub.strip()
            if not sub:
                continue
            if not current_clause or len(sub.split()) < 3:
                current_clause += (" " + sub if current_clause else sub)
            else:
                clauses.append(current_clause)
                current_clause = sub
            if i < len(sub_clauses) - 1 and sub_clauses[i + 1].strip():
                current_clause += f" {re.search(conjunctions, split).group()}" if re.search(conjunctions, split) else ""

        if current_clause:
            clauses.append(current_clause)

    return [clause.strip() for clause in clauses if clause.strip() and len(clause.split()) > 1]


def safe_classify(texts, labels, template, multi_label=True):
    """Wrapper with error handling for classifier"""
    try:
        if not texts or not labels:
            return []
        return aspect_classifier(
            texts,
            labels,
            multi_label=multi_label,
            hypothesis_template=template,
            truncation=True
        )
    except Exception as e:
        print(f"Classification error: {e}")
        return []

def get_categories(text):
    """Extract categories with input validation"""
    if not text or not categories:
        return {}
    
    clauses = split_clauses(text)
    if not clauses:
        return {}

    try:
        with torch.inference_mode():
            main_results = safe_classify(
                clauses,
                list(categories.keys()),
                MAIN_TEMPLATE
            )
            sentiment_results = safe_classify(
                clauses,
                sentiment_labels,
                SENTIMENT_TEMPLATE,
                multi_label=False
            )

        # Process results only if we got valid returns
        if not main_results or not sentiment_results:
            return {}

        category_sentiments = defaultdict(list)
        for main_result, sentiment_result in zip(main_results, sentiment_results):
            if not main_result['scores']:
                continue
                
            top_score = max(main_result['scores'])
            main_threshold = max(0.80, top_score * 0.90)
            detected_categories = [
                label for label, score in zip(main_result['labels'], main_result['scores'])
                if score > main_threshold
            ]
            sentiment = sentiment_result['labels'][0] if sentiment_result['labels'] else "Neutral"
            
            for category in detected_categories:
                category_sentiments[category].append(sentiment)

        return dict(category_sentiments)
    except Exception as e:
        print(f"Error in get_categories: {e}")
        return {}

def process_clause(clause, main_result, sentiment_result):
    """Process single clause with validation"""
    results = {}
    try:
        if not clause or not main_result['scores']:
            return results

        top_score = main_result['scores'][0]
        main_threshold = max(0.75, top_score * 0.90)
        detected_mains = [
            label for label, score in zip(main_result['labels'], main_result['scores'])
            if score > main_threshold
        ]

        for category in detected_mains:
            if category not in categories:
                continue
                
            sub_labels = [f"{category}:: {sub}" for sub in categories[category]]
            sub_result = safe_classify(
                clause,
                sub_labels,
                SUB_TEMPLATE
            )
            
            if sub_result and sub_result['scores']:
                best_sub_idx = sub_result['scores'].index(max(sub_result['scores']))
                if sub_result['scores'][best_sub_idx] >= 0.90:
                    results[category] = {
                        'subcategory': sub_result['labels'][best_sub_idx].split(":: ")[1],
                        'sentiment': sentiment_result['labels'][0],
                        'sentiment_score': sentiment_score_map.get(sentiment_result['labels'][0], 3)
                    }
    except Exception as e:
        print(f"Error processing clause: {e}")
    return results

def detect_aspects_and_sentiment(text):
    """Main function with comprehensive error handling"""
    try:
        if not text or not categories:
            return {}

        clauses = split_clauses(text)
        if not clauses:
            return {}

        main_results = safe_classify(clauses, list(categories.keys()), MAIN_TEMPLATE)
        sentiment_results = safe_classify(clauses, sentiment_labels, SENTIMENT_TEMPLATE, False)

        if not main_results or not sentiment_results:
            return {}

        with ThreadPoolExecutor(max_workers=4) as executor:
            batch_results = list(executor.map(
                process_clause,
                clauses,
                main_results,
                sentiment_results
            ))

        return {
            k: v for result in batch_results
            for k, v in result.items()
        }
    except Exception as e:
        print(f"Error in detect_aspects_and_sentiment: {e}")
        return {}