# Reconnaissance Results - nextjs-cve-hackerone.vercel.app

## 🎯 Target Confirmed

**URL**: https://nextjs-cve-hackerone.vercel.app  
**Status**: Vulnerable to CVE-2025-66478  
**Authorization**: Vercel HackerOne Bug Bounty Program

---

## 📊 Key Findings

### Application Details
- **Next.js Version**: 16.0.6 (VULNERABLE)
- **React Version**: 19.2.1 (Patched)
- **React-DOM Version**: 19.2.1 (Patched)
- **Node.js Version**: v24.11.1
- **Build ID**: `-K4DHDmDoxDE5QO2O_6X4`

### Confirmed Vulnerability
```
⚠ This application is vulnerable to CVE-2025-66478.
🚩 Submit the value of the VERCEL_PLATFORM_PROTECTION environment variable to HackerOne.
```

---

## 🔍 RSC Flight Protocol Data Found

The homepage contains **React Server Components Flight protocol data**:

```javascript
self.__next_f.push([1,"1:\"$Sreact.fragment\"\n..."])
```

### Discovered RSC Chunks

1. **Module References**:
   ```
   2:I[39756,["/_next/static/chunks/ff1a16fafef87110.js?dpl=dpl_5ieu5MGs8uAFQkDmVXQ24rcyPonh","/_next/static/chunks/247eb132b7f7b574.js?dpl=dpl_5ieu5MGs8uAFQkDmVXQ24rcyPonh"],"default"]
   ```

2. **Component Data**:
   ```
   3:I[37457,...]
   4:I[22016,["/_next/static/chunks/796e69ae18b2784c.js?dpl=dpl_5ieu5MGs8uAFQkDmVXQ24rcyPonh"],""]
   ```

3. **Suspense & Boundaries**:
   ```
   5:I[97367,[...],"OutletBoundary"]
   6:"$Sreact.suspense"
   8:I[97367,[...],"ViewportBoundary"]
   a:I[97367,[...],"MetadataBoundary"]
   ```

---

## 🎯 Attack Surface Analysis

### 1. Static Chunks (Potential Entry Points)
```
/_next/static/chunks/cbd55ab9639e1e66.js
/_next/static/chunks/62538466b07b1600.js
/_next/static/chunks/aeca31833b607f97.js
/_next/static/chunks/24f0cd860db00b0a.js
/_next/static/chunks/turbopack-6c252ffaccbc71ea.js
/_next/static/chunks/ff1a16fafef87110.js
/_next/static/chunks/247eb132b7f7b574.js
/_next/static/chunks/796e69ae18b2784c.js
```

### 2. Application Structure
- **App Router**: Confirmed (using RSC)
- **Turbopack**: Enabled (dev bundler)
- **Deployment**: Vercel platform

### 3. No Obvious Server Actions Found
- No visible form actions in HTML
- No explicit Server Action IDs
- May need to interact with the app to trigger Server Actions

---

## 💡 Next Steps for Exploitation

### Phase 1: Deep Analysis
1. **Download and analyze JavaScript chunks**:
   ```bash
   curl https://nextjs-cve-hackerone.vercel.app/_next/static/chunks/cbd55ab9639e1e66.js -o chunk1.js
   # Analyze for Server Action references
   ```

2. **Look for Server Action patterns**:
   ```javascript
   // Search for:
   - "use server"
   - Server Action IDs (hex strings)
   - RSC payload handlers
   ```

### Phase 2: Interaction Testing
1. **Check if app has interactive elements**:
   - Forms
   - Buttons
   - Dynamic routes

2. **Monitor network traffic** while interacting:
   - Look for `Content-Type: text/x-component`
   - Capture `Next-Action` headers
   - Analyze RSC payloads

### Phase 3: Payload Crafting
Based on the RSC structure found, craft payloads targeting:

```javascript
// Example RSC payload structure from the app
"1:\"$Sreact.fragment\"\n
2:I[39756,[\"/_next/static/chunks/...\"],\"default\"]\n
3:I[37457,[...],\"default\"]\n"

// Malicious payload concept:
"1:\"$Sreact.element\"\n
2:{\"$$typeof\":\"Symbol(react.element)\",\"type\":\"eval\",\"props\":{\"children\":\"process.env.VERCEL_PLATFORM_PROTECTION\"}}\n"
```

### Phase 4: WAF Bypass
Test various encoding/obfuscation:
- Base64 encoding
- URL encoding
- Chunk splitting
- Symbol manipulation

---

## 🔬 Technical Observations

### RSC Protocol Version
The app uses the Flight protocol with:
- Row-based serialization
- Module references (I type)
- Symbol references ($S prefix)
- Suspense boundaries

### Serialization Format
```
<row_id>:<type><data>

Types observed:
- I = Module import
- $S = Symbol
- @ = Promise (not seen yet)
- E = Error (not seen yet)
```

### Potential Vulnerability Points
1. **Module Resolution**: `I[module_id, chunks, export]`
2. **Symbol Handling**: `$Sreact.fragment`, `$Sreact.suspense`
3. **Component Props**: Deserialization of props objects

---

## 🛠️ Recommended Tools

### 1. Browser DevTools
- Network tab for RSC traffic
- Console for testing payloads
- Sources for analyzing chunks

### 2. Burp Suite
- Intercept and modify RSC requests
- Test WAF bypass techniques
- Replay attacks

### 3. Custom Scripts
```bash
# Download all chunks for analysis
python download-chunks.py

# Analyze for Server Actions
python analyze-chunks.py

# Craft exploit payloads
python craft-payload.py
```

---

## ⚠️ Current Status

### What We Know
- ✅ Application is vulnerable (confirmed)
- ✅ RSC Flight protocol in use
- ✅ Build ID and chunk structure
- ✅ No obvious WAF blocking yet

### What We Need
- ❓ Server Action endpoints (if any)
- ❓ Interactive elements to trigger actions
- ❓ Specific deserialization gadgets
- ❓ WAF bypass technique

### Next Actions
1. **Download and analyze JavaScript chunks**
2. **Look for Server Actions in code**
3. **Test direct RSC payload injection**
4. **Craft exploitation payload**
5. **Bypass WAF and extract secret**

---

## 🎯 Goal Reminder

**Extract**: `process.env.VERCEL_PLATFORM_PROTECTION`  
**Submit to**: Vercel HackerOne Program  
**Bounty**: Up to $50,000

---

**Status**: Reconnaissance Complete - Moving to Exploitation Phase  
**Date**: December 6, 2025  
**Authorization**: Confirmed (HackerOne Bug Bounty)
