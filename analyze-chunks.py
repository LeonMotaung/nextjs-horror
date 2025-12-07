#!/usr/bin/env python3
"""
JavaScript Chunk Analyzer for CVE-2025-66478
Analyzes Next.js chunks for Server Actions and exploitation vectors
"""

import os
import re
import json
from pathlib import Path

class ChunkAnalyzer:
    def __init__(self, chunk_dir="."):
        self.chunk_dir = chunk_dir
        self.findings = {
            'server_actions': [],
            'rsc_references': [],
            'suspicious_patterns': [],
            'module_exports': []
        }
    
    def banner(self):
        print("""
╔════════════════════════════════════════════════════════╗
║   JavaScript Chunk Analyzer                            ║
║   CVE-2025-66478 Exploitation Research                 ║
╚════════════════════════════════════════════════════════╝
        """)
    
    def find_chunks(self):
        """Find all JavaScript chunk files"""
        chunks = []
        for file in Path(self.chunk_dir).glob("*.js"):
            chunks.append(str(file))
        return chunks
    
    def analyze_chunk(self, filepath):
        """Analyze a single JavaScript chunk"""
        print(f"\n[*] Analyzing: {os.path.basename(filepath)}")
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            print(f"    Size: {len(content)} bytes")
            
            # Search for Server Actions
            server_action_patterns = [
                r'"use server"',
                r"'use server'",
                r'server.*action',
                r'Next-Action',
                r'__next_action__',
                r'createServerAction',
                r'registerServerAction',
            ]
            
            for pattern in server_action_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    print(f"    [+] Found pattern '{pattern}': {len(matches)} occurrences")
                    self.findings['server_actions'].append({
                        'file': filepath,
                        'pattern': pattern,
                        'count': len(matches)
                    })
            
            # Search for RSC references
            rsc_patterns = [
                r'\$Sreact\.',
                r'react\.fragment',
                r'react\.suspense',
                r'Flight',
                r'RSC',
                r'ServerComponent',
            ]
            
            for pattern in rsc_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    print(f"    [+] RSC pattern '{pattern}': {len(matches)} occurrences")
                    self.findings['rsc_references'].append({
                        'file': filepath,
                        'pattern': pattern,
                        'count': len(matches)
                    })
            
            # Search for suspicious patterns
            suspicious = [
                r'eval\s*\(',
                r'Function\s*\(',
                r'process\.env',
                r'require\s*\(',
                r'__proto__',
                r'constructor\.prototype',
            ]
            
            for pattern in suspicious:
                matches = re.findall(pattern, content)
                if matches:
                    print(f"    [!] SUSPICIOUS: '{pattern}': {len(matches)} occurrences")
                    self.findings['suspicious_patterns'].append({
                        'file': filepath,
                        'pattern': pattern,
                        'count': len(matches)
                    })
            
            # Extract function names
            functions = re.findall(r'function\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\(', content)
            if functions:
                print(f"    [+] Found {len(functions)} function definitions")
                if len(functions) <= 10:
                    print(f"        Functions: {', '.join(functions[:10])}")
            
            # Extract exports
            exports = re.findall(r'exports\.([a-zA-Z_$][a-zA-Z0-9_$]*)', content)
            if exports:
                unique_exports = list(set(exports))
                print(f"    [+] Found {len(unique_exports)} exports")
                self.findings['module_exports'].extend(unique_exports)
            
            return content
            
        except Exception as e:
            print(f"    [-] Error: {e}")
            return None
    
    def extract_action_ids(self, content):
        """Extract potential Server Action IDs (hex strings)"""
        # Server Action IDs are typically long hex strings
        hex_pattern = r'\b[a-f0-9]{32,}\b'
        matches = re.findall(hex_pattern, content)
        
        if matches:
            unique_ids = list(set(matches))
            print(f"\n[*] Potential Server Action IDs found: {len(unique_ids)}")
            for action_id in unique_ids[:5]:  # Show first 5
                print(f"    - {action_id}")
            return unique_ids
        return []
    
    def search_for_deserialization(self, content):
        """Look for deserialization code"""
        print("\n[*] Searching for deserialization patterns...")
        
        patterns = [
            (r'JSON\.parse', 'JSON.parse'),
            (r'parseModel', 'parseModel function'),
            (r'deserialize', 'deserialize'),
            (r'fromJSON', 'fromJSON'),
            (r'reviver', 'JSON reviver'),
        ]
        
        for pattern, name in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                print(f"    [+] Found {name}: {len(matches)} occurrences")
                
                # Try to extract context
                for match in re.finditer(pattern, content, re.IGNORECASE):
                    start = max(0, match.start() - 100)
                    end = min(len(content), match.end() + 100)
                    context = content[start:end]
                    print(f"        Context: ...{context}...")
                    break  # Show only first context
    
    def generate_report(self):
        """Generate analysis report"""
        print("\n" + "="*60)
        print("ANALYSIS REPORT")
        print("="*60)
        
        print(f"\n[*] Server Actions: {len(self.findings['server_actions'])}")
        for finding in self.findings['server_actions']:
            print(f"    - {finding['pattern']} in {os.path.basename(finding['file'])}")
        
        print(f"\n[*] RSC References: {len(self.findings['rsc_references'])}")
        for finding in self.findings['rsc_references'][:5]:
            print(f"    - {finding['pattern']} in {os.path.basename(finding['file'])}")
        
        print(f"\n[*] Suspicious Patterns: {len(self.findings['suspicious_patterns'])}")
        for finding in self.findings['suspicious_patterns']:
            print(f"    - {finding['pattern']} in {os.path.basename(finding['file'])}")
        
        print(f"\n[*] Module Exports: {len(set(self.findings['module_exports']))}")
        unique_exports = list(set(self.findings['module_exports']))
        for export in unique_exports[:10]:
            print(f"    - {export}")
        
        print("\n" + "="*60)
        
        # Save report
        with open('chunk-analysis-report.txt', 'w') as f:
            f.write("CHUNK ANALYSIS REPORT\n")
            f.write("="*60 + "\n\n")
            f.write(f"Server Actions: {len(self.findings['server_actions'])}\n")
            f.write(f"RSC References: {len(self.findings['rsc_references'])}\n")
            f.write(f"Suspicious Patterns: {len(self.findings['suspicious_patterns'])}\n")
            f.write(f"Module Exports: {len(set(self.findings['module_exports']))}\n")
        
        print("[+] Report saved to: chunk-analysis-report.txt")
    
    def run_analysis(self):
        """Run complete analysis"""
        self.banner()
        
        chunks = self.find_chunks()
        
        if not chunks:
            print("[-] No JavaScript chunks found in current directory")
            print("[*] Download chunks first using:")
            print("    curl https://nextjs-cve-hackerone.vercel.app/_next/static/chunks/cbd55ab9639e1e66.js -o chunk1.js")
            return
        
        print(f"[*] Found {len(chunks)} JavaScript file(s)")
        print("="*60)
        
        all_content = ""
        action_ids = []
        
        for chunk in chunks:
            content = self.analyze_chunk(chunk)
            if content:
                all_content += content
                ids = self.extract_action_ids(content)
                action_ids.extend(ids)
        
        # Search for deserialization in combined content
        if all_content:
            self.search_for_deserialization(all_content)
        
        # Show unique action IDs
        if action_ids:
            unique_ids = list(set(action_ids))
            print(f"\n[!] TOTAL UNIQUE ACTION IDS: {len(unique_ids)}")
            print("[*] These could be Server Action identifiers!")
            with open('action-ids.txt', 'w') as f:
                for action_id in unique_ids:
                    f.write(f"{action_id}\n")
            print("[+] Saved to: action-ids.txt")
        
        self.generate_report()
        
        print("\n[*] Next Steps:")
        print("    1. Review chunk-analysis-report.txt")
        print("    2. Test any Server Action IDs found")
        print("    3. Analyze deserialization code for vulnerabilities")
        print("    4. Craft exploitation payload")


def main():
    analyzer = ChunkAnalyzer()
    analyzer.run_analysis()


if __name__ == "__main__":
    main()
