# Test Script for Bank Statement Converter API

import requests
import sys

def test_health_check():
    """Test the health endpoint"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed:", response.json())
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False


def test_convert_pdf(pdf_path, bank):
    """Test PDF to CSV conversion"""
    try:
        with open(pdf_path, 'rb') as f:
            files = {'file': (pdf_path, f, 'application/pdf')}
            response = requests.post(
                f"http://localhost:8000/convert?bank={bank}",
                files=files,
                timeout=60
            )

        if response.status_code == 200:
            output_file = pdf_path.replace('.pdf', '_test_output.csv')
            with open(output_file, 'wb') as f:
                f.write(response.content)
            print(f"✅ Conversion successful! Output saved to: {output_file}")
            return True
        else:
            print(f"❌ Conversion failed with status {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except FileNotFoundError:
        print(f"❌ PDF file not found: {pdf_path}")
        return False
    except Exception as e:
        print(f"❌ Conversion error: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Bank Statement Converter API - Test Suite")
    print("=" * 60)
    print()

    # Test 1: Health Check
    print("Test 1: Health Check")
    print("-" * 60)
    health_ok = test_health_check()
    print()

    if not health_ok:
        print("⚠️  Server not running or not responding. Start with: python run.py")
        sys.exit(1)

    # Test 2: PDF Conversion (if PDF file provided)
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        bank = sys.argv[2] if len(sys.argv) > 2 else "axis"

        print(f"Test 2: PDF Conversion (Bank: {bank})")
        print("-" * 60)
        convert_ok = test_convert_pdf(pdf_path, bank)
        print()

        if convert_ok:
            print("=" * 60)
            print("✅ All tests passed!")
            print("=" * 60)
        else:
            print("=" * 60)
            print("❌ Some tests failed!")
            print("=" * 60)
            sys.exit(1)
    else:
        print("💡 To test PDF conversion, run:")
        print('   python test_api.py "path/to/statement.pdf" "axis"')
        print()
        print("=" * 60)
        print("✅ Health check passed!")
        print("=" * 60)

