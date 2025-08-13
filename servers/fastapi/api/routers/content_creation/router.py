"""
Content Creation API Router
API endpoints for the content creation service (Phase 1)
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import logging

from content_creation.content_service import ContentCreationService
from content_creation.system_prompts import TechnologyDomain
from api.services.llm_service import get_llm_service

# Initialize router
router = APIRouter(prefix="/api/v1/content", tags=["Content Creation"])
logger = logging.getLogger(__name__)


# Pydantic models for request/response
class CreateWorkshopRequest(BaseModel):
    topic: str = Field(..., description="The main topic for content generation")
    domain: str = Field(..., description="Technology domain (e.g., 'ai_ml', 'blockchain')")
    content_type: str = Field(default="workshop", description="Type of content to generate")
    search_depth: int = Field(default=5, ge=1, le=20, description="Number of search results to analyze")
    include_examples: bool = Field(default=True, description="Whether to include practical examples")
    include_code: bool = Field(default=True, description="Whether to include code snippets")
    slide_duration: int = Field(default=5, ge=1, le=15, description="Average duration per slide in minutes")
    include_exercises: bool = Field(default=True, description="Whether to include exercise slides")
    include_example_slides: bool = Field(default=True, description="Whether to include example slides")


class CreateCustomContentRequest(BaseModel):
    topic: str = Field(..., description="The main topic for content generation")
    custom_prompt: str = Field(..., description="Custom system prompt to use")
    content_type: str = Field(default="workshop", description="Type of content to generate")
    search_depth: int = Field(default=5, ge=1, le=20, description="Number of search results to analyze")
    include_examples: bool = Field(default=True, description="Whether to include practical examples")
    include_code: bool = Field(default=True, description="Whether to include code snippets")


class OptimizePresentationRequest(BaseModel):
    presentation_id: str = Field(..., description="ID of the presentation to optimize")
    target_duration: Optional[int] = Field(None, ge=10, le=300, description="Target duration in minutes")
    max_slides: Optional[int] = Field(None, ge=5, le=50, description="Maximum number of slides")


class SearchReferencesRequest(BaseModel):
    query: str = Field(..., description="Search query")
    domain: Optional[str] = Field(None, description="Filter by domain")
    source_type: Optional[str] = Field(None, description="Filter by source type")


# Dependency to get content creation service
def get_content_service(llm_service=Depends(get_llm_service)) -> ContentCreationService:
    return ContentCreationService(llm_service)


@router.get("/domains", response_model=List[str])
async def get_available_domains(
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Get list of available technology domains"""
    try:
        return content_service.get_available_domains()
    except Exception as e:
        logger.error(f"Error getting available domains: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get available domains")


@router.get("/domains/{domain}/prompt")
async def get_domain_prompt(
    domain: str,
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Get the system prompt for a specific domain"""
    try:
        domain_enum = TechnologyDomain(domain)
        prompt = content_service.get_domain_prompt(domain_enum)
        return {"domain": domain, "prompt": prompt}
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid domain: {domain}")
    except Exception as e:
        logger.error(f"Error getting domain prompt: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get domain prompt")


@router.post("/workshop", response_model=Dict[str, Any])
async def create_workshop_content(
    request: CreateWorkshopRequest,
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Create complete workshop content with slides and references"""
    try:
        # Validate domain
        try:
            domain_enum = TechnologyDomain(request.domain)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid domain: {request.domain}")
        
        result = await content_service.create_workshop_content(
            topic=request.topic,
            domain=domain_enum,
            content_type=request.content_type,
            search_depth=request.search_depth,
            include_examples=request.include_examples,
            include_code=request.include_code,
            slide_duration=request.slide_duration,
            include_exercises=request.include_exercises,
            include_example_slides=request.include_example_slides
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating workshop content: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create workshop content")


@router.post("/custom", response_model=Dict[str, Any])
async def create_custom_content(
    request: CreateCustomContentRequest,
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Create content using a custom system prompt"""
    try:
        result = await content_service.create_custom_content(
            topic=request.topic,
            custom_prompt=request.custom_prompt,
            content_type=request.content_type,
            search_depth=request.search_depth,
            include_examples=request.include_examples,
            include_code=request.include_code
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error creating custom content: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create custom content")


@router.get("/references/search")
async def search_references(
    query: str = Query(..., description="Search query"),
    domain: Optional[str] = Query(None, description="Filter by domain"),
    source_type: Optional[str] = Query(None, description="Filter by source type"),
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Search stored references"""
    try:
        references = content_service.search_references(query, domain, source_type)
        return {"query": query, "domain": domain, "source_type": source_type, "references": references}
    except Exception as e:
        logger.error(f"Error searching references: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to search references")


@router.get("/references/topic/{topic}")
async def get_references_by_topic(
    topic: str,
    domain: Optional[str] = Query(None, description="Filter by domain"),
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Get references for a specific topic"""
    try:
        references = content_service.get_references_by_topic(topic, domain)
        return {"topic": topic, "domain": domain, "references": references}
    except Exception as e:
        logger.error(f"Error getting references by topic: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get references by topic")


@router.get("/references/domain/{domain}")
async def get_references_by_domain(
    domain: str,
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Get references for a specific domain"""
    try:
        references = content_service.get_references_by_domain(domain)
        return {"domain": domain, "references": references}
    except Exception as e:
        logger.error(f"Error getting references by domain: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get references by domain")


@router.get("/references/collection/{collection_id}")
async def get_reference_collection(
    collection_id: str,
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Get a specific reference collection"""
    try:
        collection = content_service.get_reference_collection(collection_id)
        if not collection:
            raise HTTPException(status_code=404, detail="Reference collection not found")
        return collection
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting reference collection: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get reference collection")


@router.get("/references/statistics")
async def get_reference_statistics(
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Get statistics about stored references"""
    try:
        stats = content_service.get_reference_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error getting reference statistics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get reference statistics")


@router.get("/references/export")
async def export_references(
    format: str = Query(default="json", description="Export format (json, csv)"),
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Export all references in the specified format"""
    try:
        if format.lower() not in ["json", "csv"]:
            raise HTTPException(status_code=400, detail="Unsupported export format")
        
        exported_data = content_service.export_references(format)
        return {"format": format, "data": exported_data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting references: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to export references")


@router.post("/presentation/optimize")
async def optimize_presentation(
    request: OptimizePresentationRequest,
    content_service: ContentCreationService = Depends(get_content_service)
):
    """Optimize presentation for specific constraints"""
    try:
        # This would require storing presentations and retrieving them by ID
        # For now, return a placeholder response
        return {
            "message": "Presentation optimization would be implemented with presentation storage",
            "request": request.dict()
        }
    except Exception as e:
        logger.error(f"Error optimizing presentation: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to optimize presentation")


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "content_creation", "phase": "1"}