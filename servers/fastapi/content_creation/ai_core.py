"""
AI Core Module
Integrates AI model with reasoning and internet search capabilities.
This module processes user prompts, utilizes system prompts, and searches the web for relevant information.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import re

# Optional imports for web scraping
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    requests = None

try:
    import aiohttp
    from bs4 import BeautifulSoup
    WEB_SCRAPING_AVAILABLE = True
except ImportError:
    WEB_SCRAPING_AVAILABLE = False
    aiohttp = None
    BeautifulSoup = None

from .system_prompts import TechnologyDomain, system_prompts

# Optional import for LLM service
try:
    from api.services.llm_service import LLMService
    LLM_SERVICE_AVAILABLE = True
except ImportError:
    LLM_SERVICE_AVAILABLE = False
    LLMService = None


@dataclass
class SearchResult:
    """Data class for search results"""
    title: str
    url: str
    snippet: str
    content: Optional[str] = None
    relevance_score: float = 0.0


@dataclass
class ContentSection:
    """Data class for content sections"""
    title: str
    content: str
    key_points: List[str]
    examples: List[str]
    references: List[str]
    suggested_visuals: List[str]


@dataclass
class GeneratedContent:
    """Data class for generated content"""
    topic: str
    domain: TechnologyDomain
    sections: List[ContentSection]
    summary: str
    key_insights: List[str]
    references: List[SearchResult]
    generated_at: datetime
    metadata: Dict[str, Any]


class AICoreModule:
    """Core AI module for content generation with reasoning and search capabilities"""
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        if llm_service is None and not LLM_SERVICE_AVAILABLE:
            self.logger = logging.getLogger(__name__)
            self.logger.warning("LLM service not available - some features may not work")
        else:
            self.llm_service = llm_service
            self.logger = logging.getLogger(__name__)
        
        # Search configuration
        self.search_engines = {
            'google': self._search_google,
            'bing': self._search_bing,
            'duckduckgo': self._search_duckduckgo
        }
        
        # Content generation templates
        self.content_templates = {
            'workshop': self._generate_workshop_content,
            'lecture': self._generate_lecture_content,
            'tutorial': self._generate_tutorial_content,
            'overview': self._generate_overview_content
        }
    
    async def generate_content(
        self,
        topic: str,
        domain: TechnologyDomain,
        content_type: str = "workshop",
        search_depth: int = 5,
        include_examples: bool = True,
        include_code: bool = True
    ) -> GeneratedContent:
        """
        Generate comprehensive content for a given topic
        
        Args:
            topic: The main topic for content generation
            domain: Technology domain for specialized expertise
            content_type: Type of content to generate (workshop, lecture, tutorial, overview)
            search_depth: Number of search results to analyze
            include_examples: Whether to include practical examples
            include_code: Whether to include code snippets
            
        Returns:
            GeneratedContent object with structured content
        """
        try:
            # Step 1: Get system prompt for the domain
            system_prompt = system_prompts.get_prompt(domain)
            
            # Step 2: Search for current information
            search_results = await self._search_topic(topic, domain, search_depth)
            
            # Step 3: Analyze and filter search results
            relevant_results = await self._analyze_search_results(
                search_results, topic, domain
            )
            
            # Step 4: Generate content using the appropriate template
            content_generator = self.content_templates.get(
                content_type, self._generate_workshop_content
            )
            
            content = await content_generator(
                topic, domain, system_prompt, relevant_results,
                include_examples, include_code
            )
            
            return content
            
        except Exception as e:
            self.logger.error(f"Error generating content: {str(e)}")
            raise
    
    async def _search_topic(
        self, 
        topic: str, 
        domain: TechnologyDomain, 
        max_results: int
    ) -> List[SearchResult]:
        """Search for current information about the topic"""
        search_results = []
        
        # Create search queries
        search_queries = self._generate_search_queries(topic, domain)
        
        for query in search_queries[:3]:  # Limit to top 3 queries
            try:
                # Try different search engines
                for engine_name, search_func in self.search_engines.items():
                    try:
                        results = await search_func(query, max_results // 3)
                        search_results.extend(results)
                        break  # Use first successful engine
                    except Exception as e:
                        self.logger.warning(f"Search engine {engine_name} failed: {str(e)}")
                        continue
                        
            except Exception as e:
                self.logger.error(f"Error searching for query '{query}': {str(e)}")
                continue
        
        return search_results[:max_results]
    
    def _generate_search_queries(self, topic: str, domain: TechnologyDomain) -> List[str]:
        """Generate search queries for the topic"""
        base_queries = [
            f"{topic} {domain.value}",
            f"{topic} latest developments",
            f"{topic} best practices",
            f"{topic} examples tutorial",
            f"{topic} case studies"
        ]
        
        # Add domain-specific queries
        domain_queries = {
            TechnologyDomain.AI_ML: [f"{topic} machine learning", f"{topic} AI applications"],
            TechnologyDomain.BLOCKCHAIN: [f"{topic} blockchain", f"{topic} decentralized"],
            TechnologyDomain.CYBERSECURITY: [f"{topic} security", f"{topic} cybersecurity"],
            TechnologyDomain.CLOUD_COMPUTING: [f"{topic} cloud", f"{topic} AWS Azure GCP"],
            TechnologyDomain.IOT: [f"{topic} IoT", f"{topic} internet of things"],
            TechnologyDomain.QUANTUM_COMPUTING: [f"{topic} quantum", f"{topic} quantum computing"],
            TechnologyDomain.EDGE_COMPUTING: [f"{topic} edge computing", f"{topic} distributed"],
            TechnologyDomain.AR_VR: [f"{topic} AR VR", f"{topic} augmented reality"],
            TechnologyDomain.ROBOTICS: [f"{topic} robotics", f"{topic} automation"],
            TechnologyDomain.BIOTECH: [f"{topic} biotechnology", f"{topic} bioinformatics"],
            TechnologyDomain.GREEN_TECH: [f"{topic} sustainable", f"{topic} green technology"],
            TechnologyDomain.FINANCIAL_TECH: [f"{topic} fintech", f"{topic} financial technology"]
        }
        
        return base_queries + domain_queries.get(domain, [])
    
    async def _search_google(self, query: str, max_results: int) -> List[SearchResult]:
        """Search using Google (simplified implementation)"""
        # Note: In production, you would use Google Custom Search API
        # This is a simplified implementation
        search_results = []
        
        if not WEB_SCRAPING_AVAILABLE:
            self.logger.warning("Web scraping not available - aiohttp or beautifulsoup4 not installed")
            return search_results
        
        try:
            # Use a simple web scraping approach (for demo purposes)
            # In production, use proper APIs
            async with aiohttp.ClientSession() as session:
                search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                async with session.get(search_url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        # Parse results (simplified)
                        # In production, use proper parsing or API
                        search_results = self._parse_google_results(html, max_results)
        
        except Exception as e:
            self.logger.error(f"Google search error: {str(e)}")
        
        return search_results
    
    async def _search_bing(self, query: str, max_results: int) -> List[SearchResult]:
        """Search using Bing (simplified implementation)"""
        # Similar to Google search implementation
        return []
    
    async def _search_duckduckgo(self, query: str, max_results: int) -> List[SearchResult]:
        """Search using DuckDuckGo (simplified implementation)"""
        # Similar to Google search implementation
        return []
    
    def _parse_google_results(self, html: str, max_results: int) -> List[SearchResult]:
        """Parse Google search results (simplified)"""
        results = []
        try:
            if BeautifulSoup:
                soup = BeautifulSoup(html, 'html.parser')
                # Simplified parsing - in production use proper selectors
                # This is just a placeholder
                pass
        except Exception as e:
            self.logger.error(f"Error parsing Google results: {str(e)}")
        
        return results
    
    async def _analyze_search_results(
        self, 
        search_results: List[SearchResult], 
        topic: str, 
        domain: TechnologyDomain
    ) -> List[SearchResult]:
        """Analyze and filter search results for relevance"""
        if not search_results:
            return []
        
        # Use AI to analyze relevance
        analysis_prompt = f"""
        Analyze the following search results for relevance to the topic: "{topic}" in the domain: {domain.value}
        
        For each result, provide a relevance score (0-1) and brief explanation.
        
        Search Results:
        {json.dumps([{'title': r.title, 'snippet': r.snippet, 'url': r.url} for r in search_results], indent=2)}
        
        Return a JSON array with relevance scores and explanations.
        """
        
        try:
            response = await self.llm_service.generate_response(analysis_prompt)
            analysis = json.loads(response)
            
            # Update search results with relevance scores
            for i, result in enumerate(search_results):
                if i < len(analysis):
                    result.relevance_score = analysis[i].get('score', 0.0)
            
            # Filter and sort by relevance
            relevant_results = [
                r for r in search_results 
                if r.relevance_score > 0.3
            ]
            relevant_results.sort(key=lambda x: x.relevance_score, reverse=True)
            
            return relevant_results
            
        except Exception as e:
            self.logger.error(f"Error analyzing search results: {str(e)}")
            return search_results[:5]  # Return top 5 if analysis fails
    
    async def _generate_workshop_content(
        self,
        topic: str,
        domain: TechnologyDomain,
        system_prompt: str,
        search_results: List[SearchResult],
        include_examples: bool,
        include_code: bool
    ) -> GeneratedContent:
        """Generate workshop-style content"""
        
        # Create comprehensive prompt
        content_prompt = f"""
        {system_prompt}
        
        Create a comprehensive workshop on "{topic}" in the {domain.value} domain.
        
        Use the following search results as reference material:
        {json.dumps([{'title': r.title, 'content': r.content or r.snippet} for r in search_results], indent=2)}
        
        Requirements:
        - Create 5-8 logical sections that flow well together
        - Each section should have a clear title, content, key points, and examples
        - Include practical examples and real-world applications
        - Suggest relevant visuals or diagrams for each section
        - Include code snippets where appropriate (if include_code=True)
        - Make content engaging and interactive for workshop participants
        - Include hands-on activities or exercises where possible
        
        Format the response as JSON with the following structure:
        {{
            "sections": [
                {{
                    "title": "Section Title",
                    "content": "Detailed content...",
                    "key_points": ["Point 1", "Point 2", ...],
                    "examples": ["Example 1", "Example 2", ...],
                    "references": ["Reference 1", "Reference 2", ...],
                    "suggested_visuals": ["Visual 1", "Visual 2", ...]
                }}
            ],
            "summary": "Overall summary of the workshop",
            "key_insights": ["Insight 1", "Insight 2", ...]
        }}
        """
        
        try:
            response = await self.llm_service.generate_response(content_prompt)
            content_data = json.loads(response)
            
            # Convert to ContentSection objects
            sections = []
            for section_data in content_data.get('sections', []):
                section = ContentSection(
                    title=section_data.get('title', ''),
                    content=section_data.get('content', ''),
                    key_points=section_data.get('key_points', []),
                    examples=section_data.get('examples', []),
                    references=section_data.get('references', []),
                    suggested_visuals=section_data.get('suggested_visuals', [])
                )
                sections.append(section)
            
            return GeneratedContent(
                topic=topic,
                domain=domain,
                sections=sections,
                summary=content_data.get('summary', ''),
                key_insights=content_data.get('key_insights', []),
                references=search_results,
                generated_at=datetime.now(),
                metadata={
                    'content_type': 'workshop',
                    'include_examples': include_examples,
                    'include_code': include_code,
                    'search_results_count': len(search_results)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error generating workshop content: {str(e)}")
            raise
    
    async def _generate_lecture_content(
        self,
        topic: str,
        domain: TechnologyDomain,
        system_prompt: str,
        search_results: List[SearchResult],
        include_examples: bool,
        include_code: bool
    ) -> GeneratedContent:
        """Generate lecture-style content"""
        # Similar to workshop but focused on lecture format
        return await self._generate_workshop_content(
            topic, domain, system_prompt, search_results, include_examples, include_code
        )
    
    async def _generate_tutorial_content(
        self,
        topic: str,
        domain: TechnologyDomain,
        system_prompt: str,
        search_results: List[SearchResult],
        include_examples: bool,
        include_code: bool
    ) -> GeneratedContent:
        """Generate tutorial-style content"""
        # Similar to workshop but focused on step-by-step tutorial format
        return await self._generate_workshop_content(
            topic, domain, system_prompt, search_results, include_examples, include_code
        )
    
    async def _generate_overview_content(
        self,
        topic: str,
        domain: TechnologyDomain,
        system_prompt: str,
        search_results: List[SearchResult],
        include_examples: bool,
        include_code: bool
    ) -> GeneratedContent:
        """Generate overview-style content"""
        # Similar to workshop but focused on high-level overview format
        return await self._generate_workshop_content(
            topic, domain, system_prompt, search_results, include_examples, include_code
        )
    
    async def enhance_content_with_reasoning(
        self, 
        content: GeneratedContent,
        reasoning_depth: str = "medium"
    ) -> GeneratedContent:
        """Enhance content with additional reasoning and insights"""
        
        reasoning_prompt = f"""
        Enhance the following content with deeper reasoning and insights.
        
        Topic: {content.topic}
        Domain: {content.domain.value}
        
        Current content:
        {json.dumps([{
            'title': s.title,
            'content': s.content,
            'key_points': s.key_points
        } for s in content.sections], indent=2)}
        
        Add:
        - Deeper explanations of concepts
        - Connections between different sections
        - Critical thinking questions
        - Potential challenges and solutions
        - Future trends and implications
        
        Reasoning depth: {reasoning_depth}
        
        Return enhanced content in the same JSON format.
        """
        
        try:
            response = await self.llm_service.generate_response(reasoning_prompt)
            enhanced_data = json.loads(response)
            
            # Update content with enhanced sections
            for i, section in enumerate(content.sections):
                if i < len(enhanced_data.get('sections', [])):
                    enhanced_section = enhanced_data['sections'][i]
                    section.content = enhanced_section.get('content', section.content)
                    section.key_points.extend(enhanced_section.get('additional_points', []))
            
            return content
            
        except Exception as e:
            self.logger.error(f"Error enhancing content: {str(e)}")
            return content