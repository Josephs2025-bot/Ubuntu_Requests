import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

def create_image_directory():
    """Create directory for storing images with Ubuntu principle of sharing"""
    os.makedirs("Fetched_Images", exist_ok=True)

def get_filename_from_url(url, content_type):
    """Extract filename from URL or generate based on content type"""
    parsed = urlparse(url)
    filename = os.path.basename(parsed.path)
    
    if not filename:
        # Generate filename based on content type if not in URL
        extension = content_type.split('/')[-1]
        filename = f"downloaded_image.{extension}"
    
    return filename

def validate_image_response(response):
    """Validate response before downloading content (Respect and Practicality)"""
    # Check HTTP status
    response.raise_for_status()
    
    # Verify content type is image
    content_type = response.headers.get('content-type', '')
    if not content_type.startswith('image/'):
        raise ValueError("URL does not point to an image resource")
    
    # Check content length (limit to 10MB)
    content_length = response.headers.get('content-length')
    if content_length and int(content_length) > 10 * 1024 * 1024:
        raise ValueError("File size exceeds 10MB limit")
    
    return content_type

def calculate_image_hash(content):
    """Calculate MD5 hash for duplicate detection"""
    return hashlib.md5(content).hexdigest()

def is_duplicate_image(content, known_hashes):
    """Check if image content has been downloaded before"""
    image_hash = calculate_image_hash(content)
    return image_hash in known_hashes, image_hash

def download_image(url, known_hashes):
    """Download and validate image from URL (Community and Respect)"""
    try:
        # Head request for preliminary checks
        head_response = requests.head(url, timeout=5, allow_redirects=True)
        head_response.raise_for_status()
        
        # Validate before full download
        content_type = validate_image_response(head_response)
        
        # Full image download
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()
        
        # Validate consistency with HEAD request
        if head_response.headers.get('content-length') != response.headers.get('content-length'):
            raise ValueError("Content length mismatch between HEAD and GET requests")
        
        # Read content in chunks for memory efficiency
        content = b''
        for chunk in response.iter_content(chunk_size=8192):
            content += chunk
            if len(content) > 10 * 1024 * 1024:  # 10MB limit
                raise ValueError("File size exceeds safety limit during download")
        
        # Check for duplicates
        duplicate, image_hash = is_duplicate_image(content, known_hashes)
        if duplicate:
            raise ValueError("Duplicate image detected - already downloaded")
        
        filename = get_filename_from_url(url, content_type)
        return content, filename, image_hash
        
    except requests.exceptions.RequestException as e:
        raise ConnectionError(f"Network error: {e}")
    except Exception as e:
        raise ValueError(f"Validation error: {e}")

def load_known_hashes():
    """Load set of known image hashes for duplicate detection"""
    hash_file = Path("Fetched_Images/downloaded_hashes.txt")
    if hash_file.exists():
        return set(hash_file.read_text().splitlines())
    return set()

def save_image_hash(image_hash):
    """Save image hash to prevent future duplicates"""
    with open("Fetched_Images/downloaded_hashes.txt", "a") as f:
        f.write(f"{image_hash}\n")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    print("Ubuntu Principles: Community - Respect - Sharing - Practicality")
    print("-" * 50)
    
    create_image_directory()
    known_hashes = load_known_hashes()
    
    # Get multiple URLs from user
    urls = input("Please enter image URLs (separated by commas): ").split(',')
    
    successful_downloads = 0
    
    for url in urls:
        url = url.strip()
        if not url:
            continue
            
        try:
            content, filename, image_hash = download_image(url, known_hashes)
            
            # Save image
            filepath = os.path.join("Fetched_Images", filename)
            with open(filepath, 'wb') as f:
                f.write(content)
            
            # Update known hashes
            known_hashes.add(image_hash)
            save_image_hash(image_hash)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            successful_downloads += 1
            
        except Exception as e:
            print(f"✗ Failed to download {url}: {e}")
    
    print("\n" + "=" * 50)
    print(f"Download summary: {successful_downloads} of {len(urls)} images fetched")
    print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()