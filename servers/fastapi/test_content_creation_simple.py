#!/usr/bin/env python3
"""
Simple test script for Content Creation App - Phase 1
This script tests the basic structure without external dependencies.
"""

import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported"""
    print("🧠 Testing module imports...")
    
    try:
        from content_creation.system_prompts import TechnologyDomain, system_prompts
        print("✅ System prompts module imported successfully")
        
        # Test basic functionality
        domains = system_prompts.get_available_domains()
        print(f"✅ Found {len(domains)} technology domains")
        
        ai_ml_prompt = system_prompts.get_prompt(TechnologyDomain.AI_ML)
        print(f"✅ AI/ML prompt length: {len(ai_ml_prompt)} characters")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    
    print("✅ All imports successful!\n")
    return True


def test_file_structure():
    """Test that all required files exist"""
    print("📁 Testing file structure...")
    
    required_files = [
        "content_creation/__init__.py",
        "content_creation/system_prompts.py",
        "content_creation/ai_core.py",
        "content_creation/reference_capture.py",
        "content_creation/workshop_slides.py",
        "content_creation/content_service.py",
        "api/routers/content_creation/router.py",
        "test_content_creation.py"
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            return False
    
    print("✅ All required files exist!\n")
    return True


def test_system_prompts_structure():
    """Test the system prompts structure"""
    print("🧠 Testing system prompts structure...")
    
    try:
        from content_creation.system_prompts import TechnologyDomain, system_prompts
        
        # Test domain enumeration
        domains = list(TechnologyDomain)
        print(f"✅ Found {len(domains)} technology domains in enum")
        
        # Test getting prompts for each domain
        for domain in domains:
            prompt = system_prompts.get_prompt(domain)
            if prompt and len(prompt) > 100:
                print(f"✅ {domain.value} prompt: {len(prompt)} characters")
            else:
                print(f"❌ {domain.value} prompt too short or empty")
                return False
        
        # Test getting available domains
        available = system_prompts.get_available_domains()
        print(f"✅ Available domains: {len(available)}")
        
        # Test getting prompt summary
        summary = system_prompts.get_prompt_summary()
        print(f"✅ Prompt summary: {len(summary)} entries")
        
    except Exception as e:
        print(f"❌ Error testing system prompts: {e}")
        return False
    
    print("✅ System prompts structure tests passed!\n")
    return True


def test_data_structures():
    """Test the data structures"""
    print("📊 Testing data structures...")
    
    try:
        from content_creation.ai_core import SearchResult, ContentSection, GeneratedContent
        from content_creation.workshop_slides import Slide, WorkshopPresentation
        from content_creation.reference_capture import Reference, ReferenceCollection
        
        print("✅ All data classes imported successfully")
        
        # Test creating instances
        search_result = SearchResult(
            title="Test",
            url="https://example.com",
            snippet="Test snippet"
        )
        print("✅ SearchResult created successfully")
        
        content_section = ContentSection(
            title="Test Section",
            content="Test content",
            key_points=["Point 1", "Point 2"],
            examples=["Example 1"],
            references=["Ref 1"],
            suggested_visuals=["Visual 1"]
        )
        print("✅ ContentSection created successfully")
        
        slide = Slide(
            id="test-id",
            title="Test Slide",
            content="Test content",
            slide_type="content",
            key_points=["Point 1"],
            examples=["Example 1"],
            suggested_visuals=["Visual 1"],
            duration_minutes=5,
            order=1,
            metadata={}
        )
        print("✅ Slide created successfully")
        
    except Exception as e:
        print(f"❌ Error testing data structures: {e}")
        return False
    
    print("✅ Data structures tests passed!\n")
    return True


def main():
    """Run all tests"""
    print("🚀 Starting Content Creation App - Phase 1 Structure Tests\n")
    print("=" * 60)
    
    tests = [
        test_file_structure,
        test_imports,
        test_system_prompts_structure,
        test_data_structures
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"❌ {test.__name__} failed")
        except Exception as e:
            print(f"❌ {test.__name__} failed with exception: {e}")
    
    print("=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All structure tests passed! Phase 1 implementation is ready.")
        print("\n📋 Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Start the FastAPI server: python server.py --port 8000")
        print("3. Start the Next.js frontend: npm run dev")
        print("4. Navigate to http://localhost:3000")
        print("5. Click 'Content Creation Studio' to test the full application")
    else:
        print("❌ Some tests failed. Please check the implementation.")
        sys.exit(1)


if __name__ == "__main__":
    main()