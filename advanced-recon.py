#!/usr/bin/env python3
"""
Advanced Reconnaissance for CVE-2025-66478
Discover Next.js application structure and Server Actions
"""

import requests
import re
import json
from urllib.parse import urljoin

class NextJSRecon:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.findings = {
            'pages': [],
            'api_routes': [],
            'server_actions': [],
            'rsc_endpoints': [],
            'static_files': []
        }
    
    def banner(self):
        print("""
╔════════════════════════════════════════════════════════╗
║   Advanced Next.js Reconnaissance Tool                 ║
║   CVE-2025-66478 Research                              ║
╚════════════════════════════════════════════════════════╝
        """)
    
    def fetch_homepage(self):
        """Fetch and analyze homepage"""
        print("\n[*] Fetching homepage...")
        try:
            response = self.session.get(self.base_url)
            print(f"[+] Status: {response.status_code}")
            
            # Save HTML for analysis
            with open('homepage.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("[+] Saved to: homepage.html")
            
            return response.text
        except Exception as e:
            print(f"[-] Error: {e}")
            return None
    
    def extract_next_data(self, html):
        """Extract Next.js data from HTML"""
        print("\n[*] Extracting Next.js data...")
        
        # Look for __NEXT_DATA__ script
        next_data_pattern = r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>'
        matches = re.findall(next_data_pattern, html, re.DOTALL)
        
        if matches:
            try:
                data = json.loads(matches[0])
                print("[+] Found __NEXT_DATA__")
                
                # Save for analysis
                with open('next_data.json', 'w') as f:
                    json.dump(data, f, indent=2)
                print("[+] Saved to: next_data.json")
                
                # Extract useful info
                if 'buildId' in data:
                    print(f"[+] Build ID: {data['buildId']}")
                
                if 'page' in data:
                    print(f"[+] Current Page: {data['page']}")
                
                return data
            except json.JSONDecodeError:
                print("[-] Could not parse __NEXT_DATA__")
        else:
            print("[-] No __NEXT_DATA__ found")
        
        return None
    
    def find_server_actions(self, html):
        """Find Server Action references in HTML"""
        print("\n[*] Searching for Server Actions...")
        
        # Look for action attributes
        action_patterns = [
            r'action="([^"]*)"',
            r'formAction="([^"]*)"',
            r'Next-Action:\s*([a-f0-9]+)',
            r'server-action-([a-f0-9]+)',
        ]
        
        found_actions = set()
        for pattern in action_patterns:
            matches = re.findall(pattern, html)
            found_actions.update(matches)
        
        if found_actions:
            print(f"[+] Found {len(found_actions)} potential Server Actions:")
            for action in found_actions:
                print(f"    - {action}")
                self.findings['server_actions'].append(action)
        else:
            print("[-] No Server Actions found in HTML")
        
        return list(found_actions)
    
    def find_rsc_endpoints(self, html):
        """Find RSC endpoints"""
        print("\n[*] Searching for RSC endpoints...")
        
        # Look for _next/data patterns
        rsc_patterns = [
            r'/_next/data/([^"\']+)',
            r'/_next/static/([^"\']+)',
        ]
        
        found_endpoints = set()
        for pattern in rsc_patterns:
            matches = re.findall(pattern, html)
            found_endpoints.update(matches)
        
        if found_endpoints:
            print(f"[+] Found {len(found_endpoints)} RSC-related endpoints:")
            for endpoint in list(found_endpoints)[:10]:  # Show first 10
                print(f"    - /_next/data/{endpoint}")
        
        return list(found_endpoints)
    
    def probe_common_endpoints(self):
        """Probe common Next.js endpoints"""
        print("\n[*] Probing common endpoints...")
        
        endpoints = [
            '/',
            '/api',
            '/api/hello',
            '/_next/data',
            '/_next/static',
            '/favicon.ico',
            '/robots.txt',
            '/sitemap.xml',
        ]
        
        for endpoint in endpoints:
            url = urljoin(self.base_url, endpoint)
            try:
                response = self.session.get(url, timeout=5)
                if response.status_code != 404:
                    print(f"[+] {endpoint} - Status: {response.status_code}")
                    if response.status_code == 200:
                        self.findings['pages'].append(endpoint)
            except:
                pass
    
    def check_for_forms(self, html):
        """Find forms that might use Server Actions"""
        print("\n[*] Analyzing forms...")
        
        form_pattern = r'<form[^>]*>(.*?)</form>'
        forms = re.findall(form_pattern, html, re.DOTALL | re.IGNORECASE)
        
        print(f"[+] Found {len(forms)} form(s)")
        
        for i, form in enumerate(forms, 1):
            print(f"\n[*] Form {i}:")
            
            # Extract action
            action_match = re.search(r'action="([^"]*)"', form)
            if action_match:
                print(f"    Action: {action_match.group(1)}")
            
            # Extract method
            method_match = re.search(r'method="([^"]*)"', form, re.IGNORECASE)
            if method_match:
                print(f"    Method: {method_match.group(1)}")
            
            # Extract inputs
            inputs = re.findall(r'<input[^>]*name="([^"]*)"', form)
            if inputs:
                print(f"    Inputs: {', '.join(inputs)}")
    
    def analyze_scripts(self, html):
        """Analyze JavaScript files for Server Actions"""
        print("\n[*] Analyzing JavaScript files...")
        
        # Find script tags
        script_pattern = r'<script[^>]*src="([^"]*)"'
        scripts = re.findall(script_pattern, html)
        
        print(f"[+] Found {len(scripts)} script files")
        
        # Focus on Next.js chunks
        next_scripts = [s for s in scripts if '_next' in s or 'chunk' in s]
        
        if next_scripts:
            print(f"[+] Next.js scripts: {len(next_scripts)}")
            for script in next_scripts[:5]:  # Show first 5
                print(f"    - {script}")
    
    def test_server_action_endpoint(self, action_id):
        """Test a specific Server Action"""
        print(f"\n[*] Testing Server Action: {action_id}")
        
        headers = {
            'Content-Type': 'text/x-component',
            'Next-Action': action_id,
        }
        
        payloads = [
            '[]',
            '["test"]',
            '[null]',
            '{}',
        ]
        
        for payload in payloads:
            try:
                response = self.session.post(
                    self.base_url,
                    headers=headers,
                    data=payload
                )
                print(f"    Payload: {payload[:20]} - Status: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"    [!] SUCCESS! Response: {response.text[:100]}")
                    return response
            except Exception as e:
                print(f"    Error: {e}")
        
        return None
    
    def generate_report(self):
        """Generate reconnaissance report"""
        print("\n" + "="*60)
        print("RECONNAISSANCE REPORT")
        print("="*60)
        
        print(f"\n[*] Target: {self.base_url}")
        print(f"[*] Pages found: {len(self.findings['pages'])}")
        print(f"[*] Server Actions: {len(self.findings['server_actions'])}")
        print(f"[*] RSC Endpoints: {len(self.findings['rsc_endpoints'])}")
        
        if self.findings['server_actions']:
            print("\n[!] IMPORTANT: Server Actions found!")
            print("    Test these with the exploit-tester.py tool")
            for action in self.findings['server_actions']:
                print(f"    - {action}")
        
        print("\n[*] Next Steps:")
        print("    1. Review homepage.html for application structure")
        print("    2. Check next_data.json for build information")
        print("    3. Test any Server Actions found")
        print("    4. Analyze forms for potential entry points")
        print("="*60)
    
    def run_full_recon(self):
        """Run complete reconnaissance"""
        self.banner()
        
        print(f"[*] Target: {self.base_url}")
        print("="*60)
        
        # Fetch homepage
        html = self.fetch_homepage()
        if not html:
            print("[-] Could not fetch homepage. Exiting.")
            return
        
        # Extract Next.js data
        next_data = self.extract_next_data(html)
        
        # Find Server Actions
        actions = self.find_server_actions(html)
        
        # Find RSC endpoints
        rsc_endpoints = self.find_rsc_endpoints(html)
        
        # Probe common endpoints
        self.probe_common_endpoints()
        
        # Check forms
        self.check_for_forms(html)
        
        # Analyze scripts
        self.analyze_scripts(html)
        
        # Test any Server Actions found
        if actions:
            print("\n[*] Testing discovered Server Actions...")
            for action in actions[:3]:  # Test first 3
                self.test_server_action_endpoint(action)
        
        # Generate report
        self.generate_report()


def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python3 advanced-recon.py <target_url>")
        print("Example: python3 advanced-recon.py https://nextjs-cve-hackerone.vercel.app")
        sys.exit(1)
    
    target = sys.argv[1]
    
    recon = NextJSRecon(target)
    recon.run_full_recon()


if __name__ == "__main__":
    main()
