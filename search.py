import re
from typing import List, Dict, Any, Optional
from models import MenuItem

# Simple English stop words to filter out before keyword relevance matching
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "is", "of", "to", "for", "with", "in", "on", 
    "at", "by", "from", "something", "some", "dish", "dishes", "food", "want", "like", 
    "order", "get", "please", "me", "i", "have", "rupees", "rupee", "rs", "inr", "under", 
    "below", "above", "less", "more", "than", "between", "cheap", "expensive", "around",
    "vegetarian", "veg", "non-veg", "non-vegetarian", "spicy", "hot", "mild", "not", "no"
}

def parse_price_constraint(query: str) -> Optional[float]:
    """
    Extracts price constraints from queries like:
    - 'under 200'
    - 'below 300 rupees'
    - 'less than 150 Rs'
    - 'max 400'
    """
    query = query.lower()
    
    # Matches 'under 200', 'below 200', 'less than 200', 'max 200', 'maximum 200'
    pattern_prefix = r'(?:under|below|less than|max|maximum|budget of)\s*(?:rs\.?|rupees?)?\s*(\d+(?:\.\d+)?)'
    match = re.search(pattern_prefix, query)
    if match:
        return float(match.group(1))
        
    # Matches '200 rupees or less', '200 rs under', etc.
    pattern_suffix = r'(\d+(?:\.\d+)?)\s*(?:rs\.?|rupees?)?\s*(?:or less|under|below)'
    match = re.search(pattern_suffix, query)
    if match:
        return float(match.group(1))
        
    return None

def parse_negations(query: str) -> List[str]:
    """
    Finds negated elements like 'not fried' or 'no chicken' or 'without eggs'.
    """
    query = query.lower()
    negation_words = []
    
    # Extract "not <word>", "no <word>", "without <word>"
    matches = re.findall(r'\b(?:not|no|without)\s+(\w+)\b', query)
    for m in matches:
        # Lemmatize slightly (e.g. fried -> fry)
        word = m
        if word.endswith("ied"): # fried -> fry
            negation_words.append("fri")
        else:
            negation_words.append(word[:4]) # Match prefix
            negation_words.append(word)
            
    return negation_words

def calculate_search_score(item: MenuItem, query: str, max_price: Optional[float], negations: List[str]) -> float:
    """
    Calculates a relevance score for a menu item given the search query and parsed constraints.
    Returns 0.0 if the item is filtered out.
    """
    query_lower = query.lower()
    
    # 1. Price constraint check
    if max_price is not None and item.price > max_price:
        return 0.0
        
    # 2. Negations check (e.g. "not fried")
    item_text = f"{item.name} {item.description or ''} {item.category}".lower()
    for neg in negations:
        if neg in item_text:
            return 0.0 # Strict elimination for negation matches

    score = 1.0 # Starting score

    # 3. Dietary tags matching
    # Vegetarian Check
    is_asking_veg = "veg" in query_lower or "vegetarian" in query_lower
    # Exclude "non-veg" from matching "veg"
    is_asking_non_veg = "non-veg" in query_lower or "non veg" in query_lower or "non-vegetarian" in query_lower or "non vegetarian" in query_lower
    
    if is_asking_non_veg:
        if item.is_non_vegetarian:
            score += 4.0
        elif item.is_vegetarian:
            # If user asks for non-veg, veg is okay but rated lower.
            score += 0.5
    elif is_asking_veg:
        if item.is_vegetarian:
            score += 5.0
        else:
            # If user asks for vegetarians, strictly filter out non-veg
            return 0.0

    # Spicy Check
    is_asking_spicy = "spicy" in query_lower or "hot" in query_lower or "chili" in query_lower or "chilli" in query_lower
    is_asking_mild = "mild" in query_lower or "not spicy" in query_lower or "no spicy" in query_lower
    
    if is_asking_spicy:
        if item.is_spicy:
            score += 4.0
        else:
            # Optional: penalize non-spicy if they wanted spicy, but don't filter out completely
            score -= 1.0
    elif is_asking_mild:
        if item.is_spicy:
            return 0.0 # Filter out spicy if they want mild
        else:
            score += 2.0

    # 4. Keyword relevance calculation (TF-IDF approximation)
    # Tokenize the query
    words = re.findall(r'\b\w+\b', query_lower)
    keywords = [w for w in words if w not in STOP_WORDS and len(w) > 2]
    
    if not keywords:
        # If there are no keywords besides filters, return the current score
        return max(score, 0.1)

    matched_keywords = 0
    for keyword in keywords:
        # Match in name (higher weight)
        if keyword in item.name.lower():
            score += 8.0
            matched_keywords += 1
        # Match in description (medium weight)
        elif item.description and keyword in item.description.lower():
            score += 3.0
            matched_keywords += 1
        # Match in category
        elif keyword in item.category.lower():
            score += 5.5
            matched_keywords += 1

    # If keywords were present, but we matched none of them, lower the score
    if matched_keywords == 0:
        score = score * 0.1

    return score

def search_menu(items: List[MenuItem], query: str) -> List[Dict[str, Any]]:
    """
    Filters and ranks available menu items based on natural language query.
    """
    # Parse options once
    max_price = parse_price_constraint(query)
    negations = parse_negations(query)
    
    ranked_items = []
    
    for item in items:
        # Only search active available items
        if not item.is_available:
            continue
            
        score = calculate_search_score(item, query, max_price, negations)
        if score > 0.1:
            ranked_items.append({
                "item": item,
                "score": score
            })
            
    # Sort by score descending, then by name
    ranked_items.sort(key=lambda x: (-x["score"], x["item"].name))
    
    return ranked_items
