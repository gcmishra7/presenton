"""
Workshop Slide Mode Module
Designs a simple interface to present generated content in a slide format suitable for workshops.
"""

import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import uuid

from .ai_core import GeneratedContent, ContentSection


@dataclass
class Slide:
    """Data class for a workshop slide"""
    id: str
    title: str
    content: str
    slide_type: str  # 'title', 'content', 'example', 'exercise', 'summary'
    key_points: List[str]
    examples: List[str]
    suggested_visuals: List[str]
    duration_minutes: int
    order: int
    metadata: Dict[str, Any]


@dataclass
class WorkshopPresentation:
    """Data class for a complete workshop presentation"""
    id: str
    title: str
    topic: str
    domain: str
    slides: List[Slide]
    total_duration: int
    created_at: datetime
    metadata: Dict[str, Any]


class WorkshopSlideModule:
    """Module for creating workshop slide presentations from generated content"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Slide templates
        self.slide_templates = {
            'title': self._create_title_slide,
            'content': self._create_content_slide,
            'example': self._create_example_slide,
            'exercise': self._create_exercise_slide,
            'summary': self._create_summary_slide
        }
    
    def create_workshop_presentation(
        self, 
        content: GeneratedContent,
        slide_duration: int = 5,
        include_exercises: bool = True,
        include_examples: bool = True
    ) -> WorkshopPresentation:
        """
        Create a workshop presentation from generated content
        
        Args:
            content: Generated content to convert to slides
            slide_duration: Average duration per slide in minutes
            include_exercises: Whether to include exercise slides
            include_examples: Whether to include example slides
            
        Returns:
            WorkshopPresentation object
        """
        try:
            presentation_id = str(uuid.uuid4())
            slides = []
            
            # Create title slide
            title_slide = self._create_title_slide(content, 0)
            slides.append(title_slide)
            
            # Create content slides from sections
            slide_order = 1
            for section in content.sections:
                # Main content slide
                content_slide = self._create_content_slide(section, slide_order)
                slides.append(content_slide)
                slide_order += 1
                
                # Example slides if requested
                if include_examples and section.examples:
                    for i, example in enumerate(section.examples[:2]):  # Limit to 2 examples per section
                        example_slide = self._create_example_slide(
                            section, example, slide_order, i + 1
                        )
                        slides.append(example_slide)
                        slide_order += 1
                
                # Exercise slide if requested
                if include_exercises:
                    exercise_slide = self._create_exercise_slide(section, slide_order)
                    slides.append(exercise_slide)
                    slide_order += 1
            
            # Create summary slide
            summary_slide = self._create_summary_slide(content, slide_order)
            slides.append(summary_slide)
            
            # Calculate total duration
            total_duration = sum(slide.duration_minutes for slide in slides)
            
            return WorkshopPresentation(
                id=presentation_id,
                title=f"Workshop: {content.topic}",
                topic=content.topic,
                domain=content.domain.value,
                slides=slides,
                total_duration=total_duration,
                created_at=datetime.now(),
                metadata={
                    'original_content_id': content.topic,
                    'slide_duration': slide_duration,
                    'include_exercises': include_exercises,
                    'include_examples': include_examples,
                    'sections_count': len(content.sections),
                    'slides_count': len(slides)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error creating workshop presentation: {str(e)}")
            raise
    
    def _create_title_slide(self, content: GeneratedContent, order: int) -> Slide:
        """Create a title slide for the workshop"""
        return Slide(
            id=str(uuid.uuid4()),
            title=f"Workshop: {content.topic}",
            content=f"""
            Welcome to this workshop on {content.topic} in the {content.domain.value} domain.
            
            This workshop will cover:
            • {content.summary}
            
            Key insights you'll gain:
            {chr(10).join([f"• {insight}" for insight in content.key_insights[:3]])}
            
            Duration: {len(content.sections) * 5 + 10} minutes
            """,
            slide_type='title',
            key_points=content.key_insights[:3],
            examples=[],
            suggested_visuals=[
                f"Workshop title with {content.domain.value} theme",
                "Agenda or roadmap visualization",
                "Key learning objectives"
            ],
            duration_minutes=3,
            order=order,
            metadata={
                'workshop_topic': content.topic,
                'domain': content.domain.value,
                'key_insights_count': len(content.key_insights)
            }
        )
    
    def _create_content_slide(self, section: ContentSection, order: int) -> Slide:
        """Create a content slide from a section"""
        return Slide(
            id=str(uuid.uuid4()),
            title=section.title,
            content=section.content,
            slide_type='content',
            key_points=section.key_points,
            examples=section.examples[:2],  # Limit examples on main slide
            suggested_visuals=section.suggested_visuals,
            duration_minutes=5,
            order=order,
            metadata={
                'section_title': section.title,
                'key_points_count': len(section.key_points),
                'examples_count': len(section.examples),
                'references_count': len(section.references)
            }
        )
    
    def _create_example_slide(self, section: ContentSection, example: str, order: int, example_num: int) -> Slide:
        """Create an example slide"""
        return Slide(
            id=str(uuid.uuid4()),
            title=f"Example {example_num}: {section.title}",
            content=f"""
            Let's look at a practical example:
            
            {example}
            
            Key takeaways from this example:
            • Practical application of concepts
            • Real-world implementation
            • Common challenges and solutions
            """,
            slide_type='example',
            key_points=[
                "Practical application",
                "Real-world implementation",
                "Common challenges and solutions"
            ],
            examples=[example],
            suggested_visuals=[
                "Example visualization or diagram",
                "Code snippet or configuration",
                "Before/after comparison"
            ],
            duration_minutes=4,
            order=order,
            metadata={
                'parent_section': section.title,
                'example_number': example_num,
                'example_type': 'practical'
            }
        )
    
    def _create_exercise_slide(self, section: ContentSection, order: int) -> Slide:
        """Create an exercise slide"""
        return Slide(
            id=str(uuid.uuid4()),
            title=f"Exercise: {section.title}",
            content=f"""
            Hands-on Exercise
            
            Based on what we've learned about {section.title}, try the following:
            
            Exercise Tasks:
            • Apply the concepts we discussed
            • Work through a practical scenario
            • Discuss with your neighbor
            
            Time: 5-7 minutes
            """,
            slide_type='exercise',
            key_points=[
                "Apply concepts practically",
                "Work through scenarios",
                "Collaborate with others"
            ],
            examples=[],
            suggested_visuals=[
                "Exercise instructions",
                "Timer or countdown",
                "Group discussion prompts"
            ],
            duration_minutes=7,
            order=order,
            metadata={
                'parent_section': section.title,
                'exercise_type': 'hands_on',
                'collaboration': True
            }
        )
    
    def _create_summary_slide(self, content: GeneratedContent, order: int) -> Slide:
        """Create a summary slide"""
        return Slide(
            id=str(uuid.uuid4()),
            title="Workshop Summary",
            content=f"""
            Workshop Summary: {content.topic}
            
            What we covered:
            {chr(10).join([f"• {section.title}" for section in content.sections])}
            
            Key takeaways:
            {chr(10).join([f"• {insight}" for insight in content.key_insights])}
            
            Next steps:
            • Explore the references provided
            • Practice with the examples
            • Apply concepts in your own projects
            """,
            slide_type='summary',
            key_points=content.key_insights,
            examples=[],
            suggested_visuals=[
                "Summary mind map",
                "Key takeaways visualization",
                "Next steps roadmap"
            ],
            duration_minutes=3,
            order=order,
            metadata={
                'workshop_topic': content.topic,
                'sections_covered': len(content.sections),
                'key_insights_count': len(content.key_insights)
            }
        )
    
    def export_presentation(
        self, 
        presentation: WorkshopPresentation, 
        format: str = "json"
    ) -> str:
        """Export presentation in various formats"""
        try:
            if format.lower() == "json":
                return json.dumps(asdict(presentation), indent=2, default=str)
            
            elif format.lower() == "markdown":
                return self._export_to_markdown(presentation)
            
            elif format.lower() == "html":
                return self._export_to_html(presentation)
            
            elif format.lower() == "pptx":
                return self._export_to_pptx(presentation)
            
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            self.logger.error(f"Error exporting presentation: {str(e)}")
            return ""
    
    def _export_to_markdown(self, presentation: WorkshopPresentation) -> str:
        """Export presentation to Markdown format"""
        markdown_lines = [
            f"# {presentation.title}",
            f"",
            f"**Topic:** {presentation.topic}",
            f"**Domain:** {presentation.domain}",
            f"**Duration:** {presentation.total_duration} minutes",
            f"**Created:** {presentation.created_at.strftime('%Y-%m-%d %H:%M')}",
            f"",
            f"---",
            f""
        ]
        
        for slide in presentation.slides:
            markdown_lines.extend([
                f"## Slide {slide.order}: {slide.title}",
                f"",
                f"**Type:** {slide.slide_type}",
                f"**Duration:** {slide.duration_minutes} minutes",
                f"",
                slide.content,
                f""
            ])
            
            if slide.key_points:
                markdown_lines.extend([
                    f"### Key Points:",
                    f""
                ])
                for point in slide.key_points:
                    markdown_lines.append(f"- {point}")
                markdown_lines.append("")
            
            if slide.examples:
                markdown_lines.extend([
                    f"### Examples:",
                    f""
                ])
                for example in slide.examples:
                    markdown_lines.append(f"- {example}")
                markdown_lines.append("")
            
            if slide.suggested_visuals:
                markdown_lines.extend([
                    f"### Suggested Visuals:",
                    f""
                ])
                for visual in slide.suggested_visuals:
                    markdown_lines.append(f"- {visual}")
                markdown_lines.append("")
            
            markdown_lines.extend([
                f"---",
                f""
            ])
        
        return "\n".join(markdown_lines)
    
    def _export_to_html(self, presentation: WorkshopPresentation) -> str:
        """Export presentation to HTML format"""
        html_template = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; }}
                .slide {{ page-break-after: always; margin-bottom: 40px; }}
                .slide:last-child {{ page-break-after: avoid; }}
                .slide-title {{ font-size: 24px; font-weight: bold; color: #333; margin-bottom: 20px; }}
                .slide-content {{ font-size: 16px; line-height: 1.6; margin-bottom: 20px; }}
                .key-points {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                .examples {{ background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                .visuals {{ background-color: #fff3cd; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                .metadata {{ font-size: 12px; color: #666; }}
                @media print {{ .slide {{ page-break-after: always; }} }}
            </style>
        </head>
        <body>
            <div class="presentation">
                {slides}
            </div>
        </body>
        </html>
        """
        
        slides_html = []
        for slide in presentation.slides:
            slide_html = f"""
            <div class="slide">
                <div class="slide-title">Slide {slide.order}: {slide.title}</div>
                <div class="slide-content">{slide.content}</div>
                
                {f'<div class="key-points"><strong>Key Points:</strong><ul>{"".join([f"<li>{point}</li>" for point in slide.key_points])}</ul></div>' if slide.key_points else ''}
                
                {f'<div class="examples"><strong>Examples:</strong><ul>{"".join([f"<li>{example}</li>" for example in slide.examples])}</ul></div>' if slide.examples else ''}
                
                {f'<div class="visuals"><strong>Suggested Visuals:</strong><ul>{"".join([f"<li>{visual}</li>" for visual in slide.suggested_visuals])}</ul></div>' if slide.suggested_visuals else ''}
                
                <div class="metadata">
                    Type: {slide.slide_type} | Duration: {slide.duration_minutes} minutes
                </div>
            </div>
            """
            slides_html.append(slide_html)
        
        return html_template.format(
            title=presentation.title,
            slides="\n".join(slides_html)
        )
    
    def _export_to_pptx(self, presentation: WorkshopPresentation) -> str:
        """Export presentation to PPTX format (placeholder)"""
        # This would require python-pptx library
        # For now, return a placeholder message
        return f"PPTX export for presentation '{presentation.title}' would be implemented with python-pptx library"
    
    def get_presentation_statistics(self, presentation: WorkshopPresentation) -> Dict[str, Any]:
        """Get statistics about a presentation"""
        slide_types = {}
        total_key_points = 0
        total_examples = 0
        total_visuals = 0
        
        for slide in presentation.slides:
            slide_types[slide.slide_type] = slide_types.get(slide.slide_type, 0) + 1
            total_key_points += len(slide.key_points)
            total_examples += len(slide.examples)
            total_visuals += len(slide.suggested_visuals)
        
        return {
            'total_slides': len(presentation.slides),
            'total_duration': presentation.total_duration,
            'slide_types': slide_types,
            'total_key_points': total_key_points,
            'total_examples': total_examples,
            'total_visuals': total_visuals,
            'average_slide_duration': presentation.total_duration / len(presentation.slides) if presentation.slides else 0
        }
    
    def optimize_presentation(
        self, 
        presentation: WorkshopPresentation,
        target_duration: Optional[int] = None,
        max_slides: Optional[int] = None
    ) -> WorkshopPresentation:
        """Optimize presentation for specific constraints"""
        optimized_slides = presentation.slides.copy()
        
        # Apply duration constraint
        if target_duration:
            current_duration = sum(slide.duration_minutes for slide in optimized_slides)
            if current_duration > target_duration:
                # Reduce slide durations proportionally
                reduction_factor = target_duration / current_duration
                for slide in optimized_slides:
                    slide.duration_minutes = max(2, int(slide.duration_minutes * reduction_factor))
        
        # Apply slide count constraint
        if max_slides and len(optimized_slides) > max_slides:
            # Keep title and summary slides, prioritize content slides
            title_slides = [s for s in optimized_slides if s.slide_type == 'title']
            summary_slides = [s for s in optimized_slides if s.slide_type == 'summary']
            content_slides = [s for s in optimized_slides if s.slide_type == 'content']
            other_slides = [s for s in optimized_slides if s.slide_type not in ['title', 'summary', 'content']]
            
            # Calculate how many content slides to keep
            remaining_slots = max_slides - len(title_slides) - len(summary_slides)
            content_slides = content_slides[:remaining_slots]
            
            optimized_slides = title_slides + content_slides + summary_slides
        
        # Recalculate total duration
        total_duration = sum(slide.duration_minutes for slide in optimized_slides)
        
        # Create optimized presentation
        optimized_presentation = WorkshopPresentation(
            id=presentation.id + "_optimized",
            title=presentation.title,
            topic=presentation.topic,
            domain=presentation.domain,
            slides=optimized_slides,
            total_duration=total_duration,
            created_at=datetime.now(),
            metadata={
                **presentation.metadata,
                'optimized': True,
                'original_slides_count': len(presentation.slides),
                'optimized_slides_count': len(optimized_slides),
                'target_duration': target_duration,
                'max_slides': max_slides
            }
        )
        
        return optimized_presentation