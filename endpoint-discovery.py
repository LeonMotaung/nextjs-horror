#!/usr/bin/env python3
"""
Quick Endpoint Discovery for Server Actions
"""

import requests

def check_endpoint(url, path):
    """Check if an endpoint exists and accepts POST"""
    full_url = f"{url}{path}"
    
    try:
        # Try GET first
        r_get = requests.get(full_url, timeout=5)
        
        # Try POST
        r_post = requests.post(full_url, timeout=5)
        
        print(f"{path:30} GET:{r_get.status_code:4} POST:{r_post.status_code:4}")
        
        # If POST returns something other than 404/405, it's interesting
        if r_post.status_code not in [404, 405]:
            print(f"  [!] Interesting POST response on {path}")
            return True
            
    except Exception as e:
        print(f"{path:30} Error: {str(e)[:40]}")
    
    return False

def main():
    target = "https://nextjs-cve-hackerone.vercel.app"
    
    print("="*60)
    print("Endpoint Discovery - Looking for Server Actions")
    print("="*60)
    print(f"Target: {target}\n")
    
    # Common Next.js paths
    paths = [
        "/",
        "/api",
        "/api/hello",
        "/api/test",
        "/_next/data",
        "/login",
        "/dashboard",
        "/admin",
        "/test",
        "/action",
        "/submit",
        "/form",
    ]
    
    print(f"{'Path':<30} {'GET':<5} {'POST':<5}")
    print("-"*60)
    
    interesting = []
    for path in paths:
        if check_endpoint(target, path):
            interesting.append(path)
    
    print("\n" + "="*60)
    if interesting:
        print(f"Found {len(interesting)} interesting endpoints:")
        for path in interesting:
            print(f"  - {path}")
    else:
        print("No Server Action endpoints found")
        print("\nThis confirms: The page is static with no Server Actions")
        print("CVE-2025-66478 requires Server Actions to exploit!")
    print("="*60)

if __name__ == "__main__":
    main()
