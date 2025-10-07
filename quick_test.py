"""Quick test to verify the system is working."""
import sys

print("Testing Agentic OCR System...")
print("-" * 50)

# Test 1: Import all modules
print("\n1. Testing imports...")
try:
    from src import config, cli, model_manager, document_converter
    from src import pdf_processor, langgraph_workflow, batch_processor
    print("   ✓ All modules imported successfully")
except Exception as e:
    print(f"   ✗ Import failed: {e}")
    sys.exit(1)

# Test 2: Check key dependencies
print("\n2. Testing dependencies...")
try:
    import docling
    import langgraph
    import pydantic
    import rich
    print("   ✓ All dependencies available")
except Exception as e:
    print(f"   ✗ Dependency missing: {e}")
    sys.exit(1)

# Test 3: Check configuration
print("\n3. Testing configuration...")
try:
    from src.config import settings
    print(f"   ✓ Settings loaded")
    print(f"     - MAX_WORKERS: {settings.max_workers}")
    print(f"     - BATCH_SIZE: {settings.batch_size}")
    print(f"     - DPI: {settings.dpi}")
except Exception as e:
    print(f"   ✗ Configuration failed: {e}")
    sys.exit(1)

# Test 4: Check DocumentConverter
print("\n4. Testing DocumentConverter...")
try:
    from src.document_converter import DoclingConverter
    converter = DoclingConverter(use_vlm=False)
    print("   ✓ DocumentConverter initialized")
except Exception as e:
    print(f"   ✗ DocumentConverter failed: {e}")
    sys.exit(1)

print("\n" + "=" * 50)
print("✅ ALL TESTS PASSED!")
print("=" * 50)
print("\nSystem is ready to use. Next steps:")
print("  1. Run: python -m src.cli setup")
print("  2. Place PDFs in data/input/")
print("  3. Run: python -m src.cli batch data/input")

