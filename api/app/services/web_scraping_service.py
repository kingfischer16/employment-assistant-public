import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from typing import Optional, Dict, Any
import time
import logging
from app.utils.sanitizer import sanitize_job_title, sanitize_company_name, sanitize_job_description

logger = logging.getLogger(__name__)


class WebScrapingService:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        self.timeout = 30  # 30 seconds timeout

    def extract_job_description(self, url: str) -> Dict[str, Any]:
        """
        Extract job description from a URL.
        Returns a dictionary with title, company, description, and success status.
        """
        try:
            # Validate URL
            if not self._is_valid_url(url):
                # Check if it's a search page specifically
                if self._is_search_page_url(url):
                    return {
                        'success': False,
                        'error': 'This appears to be a search results page. Please provide a direct link to a specific job posting instead.',
                        'title': '',
                        'company': '',
                        'description': ''
                    }
                else:
                    return {
                        'success': False,
                        'error': 'Invalid URL format',
                        'title': '',
                        'company': '',
                        'description': ''
                    }

            # Fetch the page content
            response = self._fetch_page(url)
            if not response:
                return self._create_error_response(self._determine_failure_reason(url))

            # Parse the content
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract job information using different strategies
            job_data = self._extract_job_info(soup, url)

            # Clean and validate the extracted data
            job_data['title'] = self._clean_and_validate_title(job_data.get('title', ''))
            job_data['company'] = self._clean_and_validate_company(job_data.get('company', ''))
            job_data['description'] = self._clean_and_validate_description(job_data.get('description', ''))

            # Fallback: if company name is missing, try to extract from URL domain
            if not job_data['company']:
                job_data['company'] = self._extract_company_from_url(url)

            # Check if we got meaningful data
            if not job_data['title'] or not job_data['description']:
                return self._create_error_response(self._determine_failure_reason(url, job_data), job_data)

            return {
                'success': True,
                'error': '',
                'title': job_data['title'],
                'company': job_data['company'],
                'description': job_data['description']
            }

        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'Request timed out. The website took too long to respond.',
                'title': '',
                'company': '',
                'description': ''
            }
        except requests.exceptions.ConnectionError:
            return {
                'success': False,
                'error': 'Failed to connect to the website. Please check the URL.',
                'title': '',
                'company': '',
                'description': ''
            }
        except Exception as e:
            # Log detailed error for debugging (server-side only)
            logger.error(f"Web scraping failed for URL {url}: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': f'An error occurred while processing the page: {str(e)}',
                'title': '',
                'company': '',
                'description': ''
            }

    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format and check if it's a job posting URL (not search page)"""
        try:
            result = urlparse(url)
            if not all([result.scheme, result.netloc]):
                return False

            # Check if this looks like a search results page
            if self._is_search_page_url(url):
                return False

            return True
        except (ValueError, TypeError, AttributeError) as e:
            logger.debug(f"URL validation failed for {url}: {str(e)}")
            return False

    def _is_search_page_url(self, url: str) -> bool:
        """Check if URL appears to be a search results page rather than a job posting"""
        search_indicators = [
            # Query parameters that indicate search
            'q=', 'query=', 'search=', 'keyword=', 'location=', 'where=', 'page=',
            # URL paths that indicate search
            '/search', '/jobs/search', '/find-jobs', '/job-search', '/browse',
            # Search-specific domains/paths
            '/jobs?', '/careers?'
        ]

        url_lower = url.lower()
        return any(indicator in url_lower for indicator in search_indicators)

    def _has_bot_protection_headers(self, response: requests.Response) -> bool:
        """Check if response headers indicate bot protection"""
        if response.status_code == 403:
            # Check for common bot detection systems
            bot_protection_headers = ['x-datadome', 'cf-ray', 'x-amz-cf-id']
            return any(header in response.headers for header in bot_protection_headers)
        return False

    def _is_bot_protected(self, url: str, response: Optional[requests.Response] = None) -> bool:
        """Unified bot protection detection (domain + response headers)"""
        # Check domain-based protection first
        bot_protected_domains = [
            'monster.com',     # Monster.com uses DataDome anti-bot protection
            'www.monster.com', # Monster.com uses DataDome anti-bot protection
        ]

        try:
            domain = urlparse(url).netloc.lower()
            if any(protected_domain in domain for protected_domain in bot_protected_domains):
                return True
        except (ValueError, TypeError, AttributeError):
            pass

        # Check response-based protection if response provided
        if response is not None:
            return self._has_bot_protection_headers(response)

        return False

    def _fetch_page(self, url: str) -> Optional[requests.Response]:
        """Fetch page content with error handling"""
        try:
            response = self.session.get(url, timeout=self.timeout)

            # Check for bot detection/blocking before raising for status
            if self._has_bot_protection_headers(response):
                # This is likely bot detection, return None to trigger specific error handling
                return None

            response.raise_for_status()  # Raise exception for bad status codes

            # Check for empty or near-empty responses that indicate authentication walls
            if len(response.text.strip()) < 100:
                return None

            return response
        except requests.exceptions.RequestException:
            return None

    def _extract_job_info(self, soup: BeautifulSoup, url: str) -> Dict[str, str]:
        """
        Extract job information using multiple strategies based on the website
        """
        job_data = {'title': '', 'company': '', 'description': ''}

        # Try LinkedIn-specific selectors first
        if 'linkedin.com' in url:
            job_data.update(self._extract_linkedin_job(soup))

        # Try Indeed-specific selectors
        elif 'indeed.com' in url:
            job_data.update(self._extract_indeed_job(soup))

        # Try generic selectors if specific ones didn't work
        if not job_data['title'] or not job_data['description']:
            generic_data = self._extract_generic_job(soup)
            job_data.update({k: v for k, v in generic_data.items() if v and not job_data[k]})

        # Try meta tag extraction as final fallback (for Oracle, ATS systems, etc.)
        if not job_data['title'] or not job_data['description'] or not job_data['company']:
            meta_data = self._extract_meta_job(soup)
            job_data.update({k: v for k, v in meta_data.items() if v and not job_data[k]})

        return job_data

    def _extract_linkedin_job(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract job info from LinkedIn job postings"""
        title = ''
        company = ''
        description = ''

        # LinkedIn job title selectors
        title_selectors = [
            'h1.top-card-layout__title',
            '.job-details-jobs-unified-top-card__job-title h1',
            '.jobs-unified-top-card__job-title h1',
            'h1[data-automation-id="jobTitle"]'
        ]

        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text(strip=True)
                break

        # LinkedIn company selectors
        company_selectors = [
            '.top-card-layout__card .top-card-layout__entity-info a',
            '.job-details-jobs-unified-top-card__company-name a',
            '.jobs-unified-top-card__company-name a'
        ]

        for selector in company_selectors:
            element = soup.select_one(selector)
            if element:
                company = element.get_text(strip=True)
                break

        # LinkedIn description selectors
        desc_selectors = [
            '.jobs-box__html-content .jobs-description__content',
            '.jobs-description-content__text',
            '.jobs-description .jobs-description__content'
        ]

        for selector in desc_selectors:
            element = soup.select_one(selector)
            if element:
                description = element.get_text(separator='\n', strip=True)
                break

        return {'title': title, 'company': company, 'description': description}

    def _extract_indeed_job(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract job info from Indeed job postings"""
        title = ''
        company = ''
        description = ''

        # Indeed title selectors
        title_element = soup.select_one('h1[data-jk] span, .jobsearch-JobInfoHeader-title span')
        if title_element:
            title = title_element.get_text(strip=True)

        # Indeed company selectors
        company_element = soup.select_one('div[data-testid="inlineHeader-companyName"] a, .icl-u-lg-mr--sm .icl-u-xs-mr--xs')
        if company_element:
            company = company_element.get_text(strip=True)

        # Indeed description selectors
        desc_element = soup.select_one('#jobDescriptionText, .jobsearch-jobDescriptionText')
        if desc_element:
            description = desc_element.get_text(separator='\n', strip=True)

        return {'title': title, 'company': company, 'description': description}

    def _extract_generic_job(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Generic extraction using common HTML patterns"""
        title = ''
        company = ''
        description = ''

        # Generic title selectors (most job sites use h1 for job titles)
        title_selectors = [
            'h1', '.job-title', '.position-title', '.title',
            '[class*="title"]', '[class*="job-title"]'
        ]

        for selector in title_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and len(text) > 5 and len(text) < 200:  # Reasonable title length
                    title = text
                    break
            if title:
                break

        # Generic company selectors
        company_selectors = [
            '.company', '.company-name', '.employer',
            '[class*="company"]', '[class*="employer"]'
        ]

        for selector in company_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text(strip=True)
                if text and len(text) > 1 and len(text) < 100:  # Reasonable company name length
                    company = text
                    break

        # Generic description selectors
        desc_selectors = [
            '.job-description', '.description', '.job-details',
            '[class*="description"]', '[class*="job-detail"]',
            '.content', 'article', 'main'
        ]

        for selector in desc_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text(separator='\n', strip=True)
                if text and len(text) > 100:  # Must be substantial content
                    description = text
                    break

        # If still no description, try to get the largest text block
        if not description:
            all_text_elements = soup.find_all(['div', 'p', 'section'],
                                            string=lambda text: text and len(text.strip()) > 100)
            if all_text_elements:
                largest = max(all_text_elements, key=lambda x: len(x.get_text()))
                description = largest.get_text(separator='\n', strip=True)

        return {'title': title, 'company': company, 'description': description}

    def _clean_and_validate_title(self, title: str) -> str:
        """Clean and validate job title"""
        if not title:
            return ''

        # Remove extra whitespace and newlines
        title = re.sub(r'\s+', ' ', title.strip())

        # Use the existing sanitizer
        title = sanitize_job_title(title)

        # Additional validation - title should be reasonable length
        if len(title) < 3 or len(title) > 200:
            return ''

        return title

    def _clean_and_validate_company(self, company: str) -> str:
        """Clean and validate company name"""
        if not company:
            return ''

        # Remove extra whitespace
        company = re.sub(r'\s+', ' ', company.strip())

        # Use the existing sanitizer
        company = sanitize_company_name(company)

        # Additional validation
        if len(company) > 100:
            return ''

        return company

    def _clean_and_validate_description(self, description: str) -> str:
        """Clean and validate job description"""
        if not description:
            return ''

        # Clean up whitespace while preserving structure
        description = re.sub(r'\n\s*\n\s*\n+', '\n\n', description)  # Multiple newlines to double
        description = re.sub(r' +', ' ', description)  # Multiple spaces to single
        description = description.strip()

        # Use the existing sanitizer
        description = sanitize_job_description(description)

        # Must have substantial content
        if len(description) < 50:
            return ''

        return description

    def _extract_meta_job(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract job info from meta tags (OpenGraph, Twitter Card, etc.)"""
        title = ''
        company = ''
        description = ''

        # Try OpenGraph meta tags first
        og_title = soup.find('meta', property='og:title')
        if og_title:
            title = og_title.get('content', '').strip()

        og_description = soup.find('meta', property='og:description')
        if og_description:
            description = og_description.get('content', '').strip()

        # Try Twitter Card meta tags as fallback
        if not title:
            twitter_title = soup.find('meta', attrs={'name': 'twitter:title'})
            if twitter_title:
                title = twitter_title.get('content', '').strip()

        if not description:
            twitter_desc = soup.find('meta', attrs={'name': 'twitter:description'})
            if twitter_desc:
                description = twitter_desc.get('content', '').strip()

        # Try standard meta description as fallback
        if not description:
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                description = meta_desc.get('content', '').strip()

        # Try to extract company from title tag or meta tags
        if not company:
            title_tag = soup.find('title')
            if title_tag:
                title_text = title_tag.get_text().strip()
                # Often company name is in title tag
                if title_text and len(title_text) < 100:  # Reasonable company name length
                    company = title_text

        return {'title': title, 'company': company, 'description': description}

    def _extract_company_from_url(self, url: str) -> str:
        """
        Extract company name from URL domain as fallback when scraping fails.
        Examples: novonordisk.com -> Novo Nordisk, microsoft.com -> Microsoft
        """
        try:
            from urllib.parse import urlparse

            # Parse the URL to get the domain
            parsed = urlparse(url)
            domain = parsed.netloc.lower()

            # Remove www. prefix
            if domain.startswith('www.'):
                domain = domain[4:]

            # Remove common TLD endings
            if domain.endswith('.com'):
                domain = domain[:-4]
            elif domain.endswith('.org'):
                domain = domain[:-4]
            elif domain.endswith('.net'):
                domain = domain[:-4]
            elif domain.endswith('.co.uk'):
                domain = domain[:-5]
            elif domain.endswith('.ai'):
                domain = domain[:-3]

            # Handle special cases for common company domains
            company_mappings = {
                'novonordisk': 'Novo Nordisk',
                'microsoft': 'Microsoft',
                'google': 'Google',
                'amazon': 'Amazon',
                'apple': 'Apple',
                'meta': 'Meta',
                'facebook': 'Facebook',
                'linkedin': 'LinkedIn',
                'indeed': 'Indeed',
                'stackoverflow': 'Stack Overflow',
                'github': 'GitHub',
                'salesforce': 'Salesforce',
                'oracle': 'Oracle',
                'ibm': 'IBM',
                'netflix': 'Netflix',
                'spotify': 'Spotify',
                'uber': 'Uber',
                'airbnb': 'Airbnb'
            }

            if domain in company_mappings:
                return company_mappings[domain]

            # For unknown domains, capitalize the first letter and handle common separators
            if domain:
                # Replace common separators with spaces
                domain = domain.replace('-', ' ').replace('_', ' ')
                # Capitalize each word
                company_name = ' '.join(word.capitalize() for word in domain.split())
                return company_name

            return ''

        except Exception:
            return ''

    def _is_auth_protected_site(self, url: str) -> bool:
        """
        Check if the URL is from a known authentication-protected job board.
        These sites require login to view job details.
        """
        protected_domains = [
            # Add domains that actually require authentication here
        ]

        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc.lower()
            return any(protected_domain in domain for protected_domain in protected_domains)
        except (ValueError, TypeError, AttributeError):
            return False

    def _is_spa_site(self, url: str) -> bool:
        """
        Check if the URL is from a known Single Page Application (SPA) job board.
        These sites load job content dynamically via JavaScript.
        """
        spa_domains = [
            'job.jobnet.dk',  # Danish job board - Angular SPA
            'jobnet.dk',      # Danish government job portal
        ]

        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc.lower()
            return any(spa_domain in domain for spa_domain in spa_domains)
        except (ValueError, TypeError, AttributeError):
            return False

    def _create_error_response(self, error_message: str, job_data: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Create standardized error response dictionary"""
        if job_data is None:
            job_data = {'title': '', 'company': '', 'description': ''}

        return {
            'success': False,
            'error': error_message,
            'title': job_data.get('title', ''),
            'company': job_data.get('company', ''),
            'description': job_data.get('description', '')
        }

    def _determine_failure_reason(self, url: str, job_data: Optional[Dict[str, str]] = None) -> str:
        """Determine the most appropriate error message for the given URL and context"""
        # Check site-specific issues in order of priority
        if self._is_bot_protected(url):
            return 'This job board uses anti-bot protection that blocks automated access. Please copy the job information manually.'
        elif self._is_auth_protected_site(url):
            return 'This job board requires authentication to view job details. Please copy the job information manually.'
        elif self._is_spa_site(url):
            return 'This job board uses dynamic content loading that cannot be scraped automatically. Please copy the job information manually.'
        else:
            # Generic failure messages based on context
            if job_data and (job_data.get('title') or job_data.get('description')):
                return 'Could not extract meaningful job information from this page'
            else:
                return 'Failed to fetch page content'


# Singleton instance
web_scraping_service = WebScrapingService()