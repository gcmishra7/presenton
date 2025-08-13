"""
Reference Capture Module
Automatically tracks and stores references (links, article titles, etc.) for all collected materials.
"""

import json
import logging
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib
import re
from urllib.parse import urlparse, parse_qs
import sqlite3
import os

from .ai_core import SearchResult


@dataclass
class Reference:
    """Data class for captured references"""
    id: str
    title: str
    url: str
    source_type: str  # 'web', 'academic', 'video', 'document'
    domain: str
    topic: str
    relevance_score: float
    content_summary: str
    metadata: Dict[str, Any]
    captured_at: datetime
    last_accessed: datetime


@dataclass
class ReferenceCollection:
    """Data class for a collection of references"""
    id: str
    name: str
    topic: str
    domain: str
    references: List[Reference]
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any]


class ReferenceCaptureModule:
    """Module for automatically tracking and storing references"""
    
    def __init__(self, db_path: str = "references.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize the SQLite database for storing references"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create references table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS references (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL UNIQUE,
                    source_type TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    relevance_score REAL,
                    content_summary TEXT,
                    metadata TEXT,
                    captured_at TEXT NOT NULL,
                    last_accessed TEXT NOT NULL
                )
            ''')
            
            # Create collections table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS collections (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    metadata TEXT
                )
            ''')
            
            # Create collection_references table (many-to-many)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS collection_references (
                    collection_id TEXT,
                    reference_id TEXT,
                    added_at TEXT NOT NULL,
                    PRIMARY KEY (collection_id, reference_id),
                    FOREIGN KEY (collection_id) REFERENCES collections (id),
                    FOREIGN KEY (reference_id) REFERENCES references (id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def capture_references(
        self, 
        search_results: List[SearchResult], 
        topic: str, 
        domain: str
    ) -> List[Reference]:
        """Capture references from search results"""
        references = []
        
        for result in search_results:
            try:
                reference = self._create_reference_from_search_result(
                    result, topic, domain
                )
                references.append(reference)
                self._store_reference(reference)
                
            except Exception as e:
                self.logger.error(f"Error capturing reference: {str(e)}")
                continue
        
        return references
    
    def _create_reference_from_search_result(
        self, 
        result: SearchResult, 
        topic: str, 
        domain: str
    ) -> Reference:
        """Create a Reference object from a SearchResult"""
        
        # Generate unique ID
        url_hash = hashlib.md5(result.url.encode()).hexdigest()
        reference_id = f"ref_{url_hash}"
        
        # Determine source type
        source_type = self._determine_source_type(result.url)
        
        # Extract domain from URL
        parsed_url = urlparse(result.url)
        source_domain = parsed_url.netloc
        
        # Create content summary
        content_summary = self._create_content_summary(result)
        
        # Extract metadata
        metadata = self._extract_metadata(result, parsed_url)
        
        return Reference(
            id=reference_id,
            title=result.title,
            url=result.url,
            source_type=source_type,
            domain=domain,
            topic=topic,
            relevance_score=result.relevance_score,
            content_summary=content_summary,
            metadata=metadata,
            captured_at=datetime.now(),
            last_accessed=datetime.now()
        )
    
    def _determine_source_type(self, url: str) -> str:
        """Determine the source type based on URL patterns"""
        url_lower = url.lower()
        
        # Academic sources
        academic_patterns = [
            'arxiv.org', 'researchgate.net', 'scholar.google.com',
            'ieee.org', 'acm.org', 'springer.com', 'sciencedirect.com',
            'wiley.com', 'tandfonline.com', 'sage.com'
        ]
        
        # Video sources
        video_patterns = [
            'youtube.com', 'vimeo.com', 'ted.com', 'khanacademy.org'
        ]
        
        # Document sources
        document_patterns = [
            '.pdf', '.doc', '.docx', '.ppt', '.pptx'
        ]
        
        for pattern in academic_patterns:
            if pattern in url_lower:
                return 'academic'
        
        for pattern in video_patterns:
            if pattern in url_lower:
                return 'video'
        
        for pattern in document_patterns:
            if pattern in url_lower:
                return 'document'
        
        return 'web'
    
    def _create_content_summary(self, result: SearchResult) -> str:
        """Create a summary of the content"""
        if result.content:
            # Use the full content if available
            return result.content[:500] + "..." if len(result.content) > 500 else result.content
        else:
            # Use the snippet
            return result.snippet
    
    def _extract_metadata(self, result: SearchResult, parsed_url) -> Dict[str, Any]:
        """Extract metadata from the search result"""
        metadata = {
            'url_domain': parsed_url.netloc,
            'url_path': parsed_url.path,
            'url_scheme': parsed_url.scheme,
            'query_params': parse_qs(parsed_url.query),
            'title_length': len(result.title),
            'snippet_length': len(result.snippet),
            'has_content': bool(result.content)
        }
        
        # Add content length if available
        if result.content:
            metadata['content_length'] = len(result.content)
        
        return metadata
    
    def _store_reference(self, reference: Reference):
        """Store a reference in the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO references 
                (id, title, url, source_type, domain, topic, relevance_score, 
                 content_summary, metadata, captured_at, last_accessed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                reference.id,
                reference.title,
                reference.url,
                reference.source_type,
                reference.domain,
                reference.topic,
                reference.relevance_score,
                reference.content_summary,
                json.dumps(reference.metadata),
                reference.captured_at.isoformat(),
                reference.last_accessed.isoformat()
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error storing reference: {str(e)}")
            raise
    
    def create_collection(
        self, 
        name: str, 
        topic: str, 
        domain: str,
        references: List[Reference],
        metadata: Optional[Dict[str, Any]] = None
    ) -> ReferenceCollection:
        """Create a new reference collection"""
        
        collection_id = f"col_{hashlib.md5(f'{name}_{topic}_{domain}'.encode()).hexdigest()}"
        now = datetime.now()
        
        collection = ReferenceCollection(
            id=collection_id,
            name=name,
            topic=topic,
            domain=domain,
            references=references,
            created_at=now,
            updated_at=now,
            metadata=metadata or {}
        )
        
        self._store_collection(collection)
        return collection
    
    def _store_collection(self, collection: ReferenceCollection):
        """Store a collection in the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Store collection
            cursor.execute('''
                INSERT OR REPLACE INTO collections 
                (id, name, topic, domain, created_at, updated_at, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                collection.id,
                collection.name,
                collection.topic,
                collection.domain,
                collection.created_at.isoformat(),
                collection.updated_at.isoformat(),
                json.dumps(collection.metadata)
            ))
            
            # Store collection-references relationships
            for reference in collection.references:
                cursor.execute('''
                    INSERT OR REPLACE INTO collection_references 
                    (collection_id, reference_id, added_at)
                    VALUES (?, ?, ?)
                ''', (
                    collection.id,
                    reference.id,
                    datetime.now().isoformat()
                ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error storing collection: {str(e)}")
            raise
    
    def get_references_by_topic(self, topic: str, domain: Optional[str] = None) -> List[Reference]:
        """Get all references for a specific topic"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if domain:
                cursor.execute('''
                    SELECT * FROM references 
                    WHERE topic = ? AND domain = ?
                    ORDER BY relevance_score DESC, captured_at DESC
                ''', (topic, domain))
            else:
                cursor.execute('''
                    SELECT * FROM references 
                    WHERE topic = ?
                    ORDER BY relevance_score DESC, captured_at DESC
                ''', (topic,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [self._row_to_reference(row) for row in rows]
            
        except Exception as e:
            self.logger.error(f"Error getting references by topic: {str(e)}")
            return []
    
    def get_references_by_domain(self, domain: str) -> List[Reference]:
        """Get all references for a specific domain"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM references 
                WHERE domain = ?
                ORDER BY relevance_score DESC, captured_at DESC
            ''', (domain,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [self._row_to_reference(row) for row in rows]
            
        except Exception as e:
            self.logger.error(f"Error getting references by domain: {str(e)}")
            return []
    
    def get_collection(self, collection_id: str) -> Optional[ReferenceCollection]:
        """Get a specific collection by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get collection
            cursor.execute('SELECT * FROM collections WHERE id = ?', (collection_id,))
            collection_row = cursor.fetchone()
            
            if not collection_row:
                conn.close()
                return None
            
            # Get references for this collection
            cursor.execute('''
                SELECT r.* FROM references r
                JOIN collection_references cr ON r.id = cr.reference_id
                WHERE cr.collection_id = ?
                ORDER BY r.relevance_score DESC
            ''', (collection_id,))
            
            reference_rows = cursor.fetchall()
            conn.close()
            
            references = [self._row_to_reference(row) for row in reference_rows]
            
            return ReferenceCollection(
                id=collection_row[0],
                name=collection_row[1],
                topic=collection_row[2],
                domain=collection_row[3],
                references=references,
                created_at=datetime.fromisoformat(collection_row[4]),
                updated_at=datetime.fromisoformat(collection_row[5]),
                metadata=json.loads(collection_row[6]) if collection_row[6] else {}
            )
            
        except Exception as e:
            self.logger.error(f"Error getting collection: {str(e)}")
            return None
    
    def _row_to_reference(self, row) -> Reference:
        """Convert a database row to a Reference object"""
        return Reference(
            id=row[0],
            title=row[1],
            url=row[2],
            source_type=row[3],
            domain=row[4],
            topic=row[5],
            relevance_score=row[6],
            content_summary=row[7],
            metadata=json.loads(row[8]) if row[8] else {},
            captured_at=datetime.fromisoformat(row[9]),
            last_accessed=datetime.fromisoformat(row[10])
        )
    
    def search_references(
        self, 
        query: str, 
        domain: Optional[str] = None,
        source_type: Optional[str] = None
    ) -> List[Reference]:
        """Search references by query"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build query
            sql_query = '''
                SELECT * FROM references 
                WHERE (title LIKE ? OR content_summary LIKE ?)
            '''
            params = [f'%{query}%', f'%{query}%']
            
            if domain:
                sql_query += ' AND domain = ?'
                params.append(domain)
            
            if source_type:
                sql_query += ' AND source_type = ?'
                params.append(source_type)
            
            sql_query += ' ORDER BY relevance_score DESC, captured_at DESC'
            
            cursor.execute(sql_query, params)
            rows = cursor.fetchall()
            conn.close()
            
            return [self._row_to_reference(row) for row in rows]
            
        except Exception as e:
            self.logger.error(f"Error searching references: {str(e)}")
            return []
    
    def get_reference_statistics(self) -> Dict[str, Any]:
        """Get statistics about stored references"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total references
            cursor.execute('SELECT COUNT(*) FROM references')
            total_references = cursor.fetchone()[0]
            
            # References by domain
            cursor.execute('''
                SELECT domain, COUNT(*) FROM references 
                GROUP BY domain 
                ORDER BY COUNT(*) DESC
            ''')
            references_by_domain = dict(cursor.fetchall())
            
            # References by source type
            cursor.execute('''
                SELECT source_type, COUNT(*) FROM references 
                GROUP BY source_type 
                ORDER BY COUNT(*) DESC
            ''')
            references_by_type = dict(cursor.fetchall())
            
            # Total collections
            cursor.execute('SELECT COUNT(*) FROM collections')
            total_collections = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_references': total_references,
                'total_collections': total_collections,
                'references_by_domain': references_by_domain,
                'references_by_type': references_by_type
            }
            
        except Exception as e:
            self.logger.error(f"Error getting statistics: {str(e)}")
            return {}
    
    def export_references(self, format: str = "json") -> str:
        """Export all references in the specified format"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM references ORDER BY captured_at DESC')
            rows = cursor.fetchall()
            conn.close()
            
            references = [self._row_to_reference(row) for row in rows]
            
            if format.lower() == "json":
                return json.dumps([asdict(ref) for ref in references], indent=2, default=str)
            elif format.lower() == "csv":
                # Convert to CSV format
                csv_lines = ["id,title,url,source_type,domain,topic,relevance_score,captured_at"]
                for ref in references:
                    csv_lines.append(f'"{ref.id}","{ref.title}","{ref.url}","{ref.source_type}","{ref.domain}","{ref.topic}",{ref.relevance_score},"{ref.captured_at}"')
                return "\n".join(csv_lines)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            self.logger.error(f"Error exporting references: {str(e)}")
            return ""