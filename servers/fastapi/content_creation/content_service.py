"""
Content Creation Service
Main service that orchestrates all content creation modules for Phase 1.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import asdict
from datetime import datetime

from .system_prompts import TechnologyDomain, system_prompts
from .ai_core import AICoreModule, GeneratedContent
from .reference_capture import ReferenceCaptureModule
from .workshop_slides import WorkshopSlideModule, WorkshopPresentation
from api.services.llm_service import LLMService


class ContentCreationService:
    """Main service for content creation and curation"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.logger = logging.getLogger(__name__)
        
        # Initialize modules
        self.ai_core = AICoreModule(llm_service)
        self.reference_capture = ReferenceCaptureModule()
        self.workshop_slides = WorkshopSlideModule()
    
    async def create_workshop_content(
        self,
        topic: str,
        domain: TechnologyDomain,
        content_type: str = "workshop",
        search_depth: int = 5,
        include_examples: bool = True,
        include_code: bool = True,
        slide_duration: int = 5,
        include_exercises: bool = True,
        include_example_slides: bool = True
    ) -> Dict[str, Any]:
        """
        Create complete workshop content with slides and references
        
        Args:
            topic: The main topic for content generation
            domain: Technology domain for specialized expertise
            content_type: Type of content to generate
            search_depth: Number of search results to analyze
            include_examples: Whether to include practical examples
            include_code: Whether to include code snippets
            slide_duration: Average duration per slide in minutes
            include_exercises: Whether to include exercise slides
            include_example_slides: Whether to include example slides
            
        Returns:
            Dictionary containing generated content, slides, and references
        """
        try:
            self.logger.info(f"Starting content creation for topic: {topic} in domain: {domain.value}")
            
            # Step 1: Generate content using AI Core
            content = await self.ai_core.generate_content(
                topic=topic,
                domain=domain,
                content_type=content_type,
                search_depth=search_depth,
                include_examples=include_examples,
                include_code=include_code
            )
            
            # Step 2: Capture references
            references = self.reference_capture.capture_references(
                content.references, topic, domain.value
            )
            
            # Step 3: Create reference collection
            reference_collection = self.reference_capture.create_collection(
                name=f"Workshop: {topic}",
                topic=topic,
                domain=domain.value,
                references=references,
                metadata={
                    'content_type': content_type,
                    'search_depth': search_depth,
                    'include_examples': include_examples,
                    'include_code': include_code
                }
            )
            
            # Step 4: Create workshop slides
            presentation = self.workshop_slides.create_workshop_presentation(
                content=content,
                slide_duration=slide_duration,
                include_exercises=include_exercises,
                include_examples=include_example_slides
            )
            
            # Step 5: Get statistics
            presentation_stats = self.workshop_slides.get_presentation_statistics(presentation)
            reference_stats = self.reference_capture.get_reference_statistics()
            
            return {
                'content': asdict(content),
                'presentation': asdict(presentation),
                'references': {
                    'collection': asdict(reference_collection),
                    'statistics': reference_stats
                },
                'statistics': {
                    'presentation': presentation_stats,
                    'content_sections': len(content.sections),
                    'total_references': len(references),
                    'total_slides': len(presentation.slides),
                    'total_duration': presentation.total_duration
                },
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'topic': topic,
                    'domain': domain.value,
                    'content_type': content_type,
                    'search_depth': search_depth,
                    'include_examples': include_examples,
                    'include_code': include_code,
                    'slide_duration': slide_duration,
                    'include_exercises': include_exercises,
                    'include_example_slides': include_example_slides
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error creating workshop content: {str(e)}")
            raise
    
    async def enhance_content_with_reasoning(
        self,
        content: GeneratedContent,
        reasoning_depth: str = "medium"
    ) -> GeneratedContent:
        """Enhance content with additional reasoning and insights"""
        return await self.ai_core.enhance_content_with_reasoning(content, reasoning_depth)
    
    def get_available_domains(self) -> List[str]:
        """Get list of available technology domains"""
        return [domain.value for domain in system_prompts.get_available_domains()]
    
    def get_domain_prompt(self, domain: TechnologyDomain) -> str:
        """Get the system prompt for a specific domain"""
        return system_prompts.get_prompt(domain)
    
    def search_references(
        self,
        query: str,
        domain: Optional[str] = None,
        source_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search stored references"""
        references = self.reference_capture.search_references(query, domain, source_type)
        return [asdict(ref) for ref in references]
    
    def get_references_by_topic(self, topic: str, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get references for a specific topic"""
        references = self.reference_capture.get_references_by_topic(topic, domain)
        return [asdict(ref) for ref in references]
    
    def get_references_by_domain(self, domain: str) -> List[Dict[str, Any]]:
        """Get references for a specific domain"""
        references = self.reference_capture.get_references_by_domain(domain)
        return [asdict(ref) for ref in references]
    
    def get_reference_collection(self, collection_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific reference collection"""
        collection = self.reference_capture.get_collection(collection_id)
        return asdict(collection) if collection else None
    
    def export_presentation(
        self,
        presentation: WorkshopPresentation,
        format: str = "json"
    ) -> str:
        """Export presentation in various formats"""
        return self.workshop_slides.export_presentation(presentation, format)
    
    def optimize_presentation(
        self,
        presentation: WorkshopPresentation,
        target_duration: Optional[int] = None,
        max_slides: Optional[int] = None
    ) -> WorkshopPresentation:
        """Optimize presentation for specific constraints"""
        return self.workshop_slides.optimize_presentation(presentation, target_duration, max_slides)
    
    def get_reference_statistics(self) -> Dict[str, Any]:
        """Get statistics about stored references"""
        return self.reference_capture.get_reference_statistics()
    
    def export_references(self, format: str = "json") -> str:
        """Export all references in the specified format"""
        return self.reference_capture.export_references(format)
    
    async def create_custom_content(
        self,
        topic: str,
        custom_prompt: str,
        content_type: str = "workshop",
        search_depth: int = 5,
        include_examples: bool = True,
        include_code: bool = True
    ) -> Dict[str, Any]:
        """
        Create content using a custom system prompt
        
        Args:
            topic: The main topic for content generation
            custom_prompt: Custom system prompt to use
            content_type: Type of content to generate
            search_depth: Number of search results to analyze
            include_examples: Whether to include practical examples
            include_code: Whether to include code snippets
            
        Returns:
            Dictionary containing generated content and metadata
        """
        try:
            self.logger.info(f"Creating custom content for topic: {topic}")
            
            # Create a temporary domain for custom prompt
            custom_domain = TechnologyDomain.GENERAL
            
            # Generate content using custom prompt
            content_prompt = f"""
            {custom_prompt}
            
            Create comprehensive content on "{topic}".
            
            Requirements:
            - Create 5-8 logical sections that flow well together
            - Each section should have a clear title, content, key points, and examples
            - Include practical examples and real-world applications
            - Suggest relevant visuals or diagrams for each section
            - Include code snippets where appropriate (if include_code=True)
            - Make content engaging and educational
            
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
                "summary": "Overall summary",
                "key_insights": ["Insight 1", "Insight 2", ...]
            }}
            """
            
            response = await self.llm_service.generate_response(content_prompt)
            content_data = self._parse_content_response(response)
            
            # Create GeneratedContent object
            from .ai_core import ContentSection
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
            
            content = GeneratedContent(
                topic=topic,
                domain=custom_domain,
                sections=sections,
                summary=content_data.get('summary', ''),
                key_insights=content_data.get('key_insights', []),
                references=[],  # No search results for custom content
                generated_at=datetime.now(),
                metadata={
                    'content_type': content_type,
                    'custom_prompt': True,
                    'include_examples': include_examples,
                    'include_code': include_code
                }
            )
            
            return {
                'content': asdict(content),
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'topic': topic,
                    'domain': custom_domain.value,
                    'content_type': content_type,
                    'custom_prompt': True,
                    'include_examples': include_examples,
                    'include_code': include_code
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error creating custom content: {str(e)}")
            raise
    
    def _parse_content_response(self, response: str) -> Dict[str, Any]:
        """Parse the AI response into structured content"""
        import json
        try:
            # Try to parse as JSON
            return json.loads(response)
        except json.JSONDecodeError:
            # If JSON parsing fails, try to extract JSON from the response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            # If all else fails, create a basic structure
            self.logger.warning("Failed to parse AI response as JSON, creating basic structure")
            return {
                'sections': [
                    {
                        'title': 'Content',
                        'content': response,
                        'key_points': [],
                        'examples': [],
                        'references': [],
                        'suggested_visuals': []
                    }
                ],
                'summary': 'Generated content',
                'key_insights': []
            }