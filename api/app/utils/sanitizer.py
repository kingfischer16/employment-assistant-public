"""
Input sanitization utilities for preventing XSS and prompt injection attacks.
Simple, focused implementation that preserves functionality while ensuring security.
"""

import html
import re
from typing import Optional


def sanitize_text_input(text: Optional[str], max_length: Optional[int] = None) -> str:
    """
    Sanitize text input by removing dangerous content while preserving legitimate text.
    
    Args:
        text: Input text to sanitize
        max_length: Optional maximum length to enforce
        
    Returns:
        Sanitized text safe for database storage and LLM processing
    """
    if not text:
        return ""
    
    # Strip whitespace
    text = text.strip()
    
    # Enforce max length if specified
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    # HTML escape to prevent XSS
    text = html.escape(text)
    
    # Remove dangerous script-like patterns that could be prompt injections
    # Remove script tags (case insensitive)
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    
    # Remove javascript: links
    text = re.sub(r'javascript\s*:', '', text, flags=re.IGNORECASE)
    
    # Remove on* event handlers (onclick, onload, etc.)
    text = re.sub(r'\son\w+\s*=\s*["\']?[^"\'>]*["\']?', '', text, flags=re.IGNORECASE)
    
    # Remove excessive whitespace and normalize line breaks
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\n+', '\n', text)
    
    return text.strip()


def sanitize_url(url: Optional[str]) -> Optional[str]:
    """
    Sanitize URL input to ensure it's safe and well-formed.
    
    Args:
        url: URL string to sanitize
        
    Returns:
        Sanitized URL or None if invalid
    """
    if not url:
        return None
        
    url = url.strip()
    
    # Basic URL validation - must start with http:// or https://
    if not re.match(r'^https?://', url, re.IGNORECASE):
        # If it looks like a domain, add https://
        if re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', url):
            url = f"https://{url}"
        else:
            return None
    
    # Remove dangerous patterns
    url = re.sub(r'javascript\s*:', '', url, flags=re.IGNORECASE)
    url = re.sub(r'data\s*:', '', url, flags=re.IGNORECASE)
    url = re.sub(r'vbscript\s*:', '', url, flags=re.IGNORECASE)
    
    # Basic length check
    if len(url) > 2000:  # Reasonable URL length limit
        return None
        
    return url


def sanitize_job_description(description: str) -> str:
    """
    Specialized sanitization for job descriptions.
    Preserves formatting while ensuring security.
    
    Args:
        description: Job description text
        
    Returns:
        Sanitized job description
    """
    if not description:
        return ""
    
    # Basic sanitization
    description = sanitize_text_input(description, max_length=8000)
    
    # Preserve some formatting by converting back common HTML entities
    # that are safe and useful for job descriptions
    description = description.replace('&amp;', '&')
    description = description.replace('&lt;', '<')
    description = description.replace('&gt;', '>')
    
    # Remove any potential prompt injection patterns specific to LLMs
    # Remove instructions that could hijack the LLM
    dangerous_patterns = [
        r'ignore\s+previous\s+instructions',
        r'forget\s+everything',
        r'act\s+as\s+if',
        r'pretend\s+to\s+be',
        r'roleplay\s+as',
    ]
    
    for pattern in dangerous_patterns:
        description = re.sub(pattern, '', description, flags=re.IGNORECASE)
    
    return description.strip()


def sanitize_company_name(name: str) -> str:
    """
    Sanitize company name input.
    
    Args:
        name: Company name
        
    Returns:
        Sanitized company name
    """
    return sanitize_text_input(name, max_length=100)


def sanitize_job_title(title: str) -> str:
    """
    Sanitize job title input.
    
    Args:
        title: Job title
        
    Returns:
        Sanitized job title
    """
    return sanitize_text_input(title, max_length=100)


def sanitize_general_text(text: str, max_length: int = 5000) -> str:
    """
    General text sanitization for user profile data.
    
    Args:
        text: Text to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    return sanitize_text_input(text, max_length=max_length)