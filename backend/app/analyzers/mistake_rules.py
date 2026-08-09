"""
SiteX — Mistake Rules Database
25+ predefined rules that map scan evidence to actionable mistakes.
Each rule includes severity, proof templates, framework-specific fixes, time estimates, and explanations.
"""

MISTAKE_RULES = [
    # ━━━ SECURITY: Header Issues ━━━
    {
        "id": "SEC-001",
        "title": "Content-Security-Policy Header Missing",
        "category": "security",
        "severity": "critical",
        "prevalence": 78,
        "check": {
            "type": "header_missing",
            "header": "Content-Security-Policy",
        },
        "what_it_is": "A browser feature that acts as an allowlist, telling the browser exactly which external domains are permitted to load scripts, styles, or images on your page.",
        "how_it_happens": "Modern frameworks (Next.js, Express) don't include this by default because it requires knowing every third-party service you use. Developers often skip it because configuring it can break the site if done incorrectly.",
        "risk": "Cross-Site Scripting (XSS) attacks can inject malicious scripts into your site, stealing user data or hijacking sessions",
        "fixes": {
            "Next.js": {
                "file": "next.config.js",
                "code": """// next.config.js
module.exports = {
  async headers() {
    return [{
      source: '/(.*)',
      headers: [{
        key: 'Content-Security-Policy',
        value: "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:;"
      }]
    }]
  }
}""",
            },
            "Express": {
                "file": "server.js",
                "code": """const helmet = require('helmet');
app.use(helmet.contentSecurityPolicy({
  directives: {
    defaultSrc: ["'self'"],
    scriptSrc: ["'self'"],
    styleSrc: ["'self'", "'unsafe-inline'"],
    imgSrc: ["'self'", "data:", "https:"],
  }
}));""",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": """add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:;" always;""",
            },
        },
        "time_to_fix": "15 minutes",
    },
    {
        "id": "SEC-002",
        "title": "Strict-Transport-Security (HSTS) Missing",
        "category": "security",
        "severity": "critical",
        "prevalence": 65,
        "check": {
            "type": "header_missing",
            "header": "Strict-Transport-Security",
        },
        "what_it_is": "A security header (HSTS) that forces browsers to strictly use HTTPS connections with your site, completely rejecting any HTTP attempts.",
        "how_it_happens": "Often missed when configuring a new server (like Nginx) or when deploying an app behind a proxy. Even if you redirect HTTP to HTTPS, without HSTS, the initial redirect is still vulnerable.",
        "risk": "Without HSTS, attackers can perform man-in-the-middle attacks by downgrading HTTPS to HTTP",
        "fixes": {
            "Next.js": {
                "file": "next.config.js",
                "code": """// next.config.js
module.exports = {
  async headers() {
    return [{
      source: '/(.*)',
      headers: [{
        key: 'Strict-Transport-Security',
        value: 'max-age=31536000; includeSubDomains; preload'
      }]
    }]
  }
}""",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": 'add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;',
            },
            "Apache": {
                "file": ".htaccess",
                "code": 'Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"',
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEC-003",
        "title": "X-Frame-Options Header Missing",
        "category": "security",
        "severity": "high",
        "prevalence": 55,
        "check": {
            "type": "header_missing",
            "header": "X-Frame-Options",
        },
        "what_it_is": "A header that tells the browser whether your site is allowed to be embedded inside an <iframe> on another website.",
        "how_it_happens": "It's an older security header that many developers assume is handled by their hosting provider automatically. It must be explicitly set in your web server or application framework.",
        "risk": "Your site can be embedded in iframes on malicious sites, enabling clickjacking attacks that trick users into clicking hidden buttons",
        "fixes": {
            "Next.js": {
                "file": "next.config.js",
                "code": """headers: [{
  key: 'X-Frame-Options',
  value: 'DENY'
}]""",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": 'add_header X-Frame-Options "DENY" always;',
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEC-004",
        "title": "X-Content-Type-Options Header Missing",
        "category": "security",
        "severity": "high",
        "prevalence": 52,
        "check": {
            "type": "header_missing",
            "header": "X-Content-Type-Options",
        },
        "what_it_is": "A directive that forces the browser to strictly respect the content types your server declares, preventing the browser from 'guessing' (MIME-sniffing) what a file is.",
        "how_it_happens": "Often omitted by default in minimal server setups. It requires manually adding the header 'nosniff' to all HTTP responses.",
        "risk": "Browsers may MIME-sniff responses, treating non-executable files as scripts — enabling drive-by attacks",
        "fixes": {
            "Next.js": {
                "file": "next.config.js",
                "code": """headers: [{
  key: 'X-Content-Type-Options',
  value: 'nosniff'
}]""",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": 'add_header X-Content-Type-Options "nosniff" always;',
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEC-005",
        "title": "Referrer-Policy Header Missing",
        "category": "security",
        "severity": "medium",
        "prevalence": 60,
        "check": {
            "type": "header_missing",
            "header": "Referrer-Policy",
        },
        "what_it_is": "A policy that controls how much tracking information (like the full URL of the page you were just on) is sent to external websites when a user clicks a link.",
        "how_it_happens": "If not set, older browsers might send the entire URL path (including secret tokens or session IDs in the URL) to external analytics or linked sites.",
        "risk": "Full URL (including query parameters with tokens/IDs) may be leaked to external sites through the Referer header",
        "fixes": {
            "Next.js": {
                "file": "next.config.js",
                "code": """headers: [{
  key: 'Referrer-Policy',
  value: 'strict-origin-when-cross-origin'
}]""",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": 'add_header Referrer-Policy "strict-origin-when-cross-origin" always;',
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEC-006",
        "title": "Permissions-Policy Header Missing",
        "category": "security",
        "severity": "medium",
        "prevalence": 72,
        "check": {
            "type": "header_missing",
            "header": "Permissions-Policy",
        },
        "what_it_is": "A header that allows you to disable specific browser features (like the camera, microphone, or geolocation) across your entire application.",
        "how_it_happens": "This is a newer security standard (formerly Feature-Policy). Many developers simply aren't aware it exists, so it gets left out of boilerplate configs.",
        "risk": "Third-party scripts embedded on your site could access camera, microphone, geolocation, or other sensitive browser APIs",
        "fixes": {
            "Next.js": {
                "file": "next.config.js",
                "code": """headers: [{
  key: 'Permissions-Policy',
  value: 'camera=(), microphone=(), geolocation=()'
}]""",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": 'add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;',
            },
        },
        "time_to_fix": "10 minutes",
    },

    # ━━━ SECURITY: SSL Issues ━━━
    {
        "id": "SEC-007",
        "title": "SSL Certificate Not Using HTTPS",
        "category": "security",
        "severity": "critical",
        "prevalence": 15,
        "check": {
            "type": "ssl_status",
            "status": "not_https",
        },
        "what_it_is": "HTTPS ensures that all communication between the user's browser and your server is encrypted.",
        "how_it_happens": "Usually occurs when a site is deployed on an unmanaged VPS without configuring Let's Encrypt or routing through a CDN like Cloudflare.",
        "risk": "All data transmitted between users and your site is visible to anyone on the network — passwords, form data, cookies",
        "fixes": {
            "Vercel": {
                "file": "vercel.json",
                "code": "HTTPS is automatic on Vercel — no action needed if deployed there",
            },
            "Nginx": {
                "file": "nginx.conf",
                "code": """server {
    listen 80;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/yourdomain/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain/privkey.pem;
}""",
            },
        },
        "time_to_fix": "30 minutes",
    },
    {
        "id": "SEC-008",
        "title": "SSL Certificate Expiring Soon",
        "category": "security",
        "severity": "high",
        "prevalence": 20,
        "check": {
            "type": "ssl_status",
            "status": "expiring_soon",
        },
        "what_it_is": "SSL certificates have a validity period (usually 90 days for Let's Encrypt or 1 year for others) and must be renewed.",
        "how_it_happens": "Happens when auto-renewal scripts (like certbot cron jobs) fail silently, or when a manual certificate isn't updated in time.",
        "risk": "If the SSL certificate expires, browsers will show scary security warnings and users won't be able to access your site",
        "fixes": {
            "General": {
                "file": "crontab",
                "code": """# Auto-renew with certbot
0 0 1 * * certbot renew --quiet""",
            },
        },
        "time_to_fix": "15 minutes",
    },

    # ━━━ SECURITY: Server Exposure ━━━
    {
        "id": "SEC-009",
        "title": "Server Version Exposed in Headers",
        "category": "security",
        "severity": "high",
        "prevalence": 60,
        "check": {
            "type": "server_version_exposed",
        },
        "what_it_is": "The 'Server' HTTP header broadcasts the exact software and version your server is running (e.g., 'nginx/1.18.0').",
        "how_it_happens": "Most web servers (Nginx, Apache, IIS) broadcast their exact version number by default. It must be manually turned off in the config.",
        "risk": "Attackers can look up known vulnerabilities (CVEs) for the exact server version and exploit them",
        "fixes": {
            "Nginx": {
                "file": "nginx.conf",
                "code": "server_tokens off;",
            },
            "Apache": {
                "file": "httpd.conf",
                "code": """ServerTokens Prod
ServerSignature Off""",
            },
            "Express": {
                "file": "server.js",
                "code": "app.disable('x-powered-by');",
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEC-010",
        "title": "X-Powered-By Header Exposed",
        "category": "security",
        "severity": "medium",
        "prevalence": 45,
        "check": {
            "type": "header_present_bad",
            "header": "X-Powered-By",
        },
        "what_it_is": "A vanity header that automatically advertises which framework or language your backend is using (e.g., 'Express', 'Next.js', 'PHP').",
        "how_it_happens": "Frameworks inject this by default. Express.js and Next.js both do this unless explicitly told not to.",
        "risk": "Reveals the backend technology, making it easier for attackers to find and exploit known vulnerabilities",
        "fixes": {
            "Express": {
                "file": "server.js",
                "code": "app.disable('x-powered-by');",
            },
            "Next.js": {
                "file": "next.config.js",
                "code": """module.exports = {
  poweredByHeader: false,
}""",
            },
        },
        "time_to_fix": "2 minutes",
    },

    # ━━━ SECURITY: CORS Issues ━━━
    {
        "id": "SEC-011",
        "title": "CORS Wildcard (*) Access-Control-Allow-Origin",
        "category": "security",
        "severity": "high",
        "prevalence": 35,
        "check": {
            "type": "cors_wildcard",
        },
        "what_it_is": "CORS dictates which frontend domains are allowed to communicate with your backend API. A wildcard (*) means ANY website can connect.",
        "how_it_happens": "During development, developers often set CORS to '*' to bypass local errors, and then forget to lock it down to their production domain before deploying.",
        "risk": "Any website can make requests to your API and read the response — potential data theft if user is authenticated",
        "fixes": {
            "Express": {
                "file": "server.js",
                "code": """const cors = require('cors');
app.use(cors({
  origin: ['https://yourdomain.com'],
  credentials: true
}));""",
            },
            "Next.js": {
                "file": "next.config.js",
                "code": """// Set specific origins in API routes
res.setHeader('Access-Control-Allow-Origin', 'https://yourdomain.com');""",
            },
        },
        "time_to_fix": "10 minutes",
    },

    # ━━━ SECURITY: Cookie Issues ━━━
    {
        "id": "SEC-012",
        "title": "Cookies Missing HttpOnly Flag",
        "category": "security",
        "severity": "high",
        "prevalence": 40,
        "check": {
            "type": "cookie_missing_flag",
            "flag": "httponly",
        },
        "what_it_is": "A flag that prevents any client-side JavaScript from accessing the cookie.",
        "how_it_happens": "Occurs when developers manually set cookies or session tokens but forget to pass the `httpOnly: true` option in their backend framework.",
        "risk": "JavaScript can read cookie values — XSS attacks can steal session tokens and hijack user accounts",
        "fixes": {
            "Express": {
                "file": "server.js",
                "code": """res.cookie('session', token, {
  httpOnly: true,
  secure: true,
  sameSite: 'strict'
});""",
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEC-013",
        "title": "Cookies Missing Secure Flag",
        "category": "security",
        "severity": "high",
        "prevalence": 38,
        "check": {
            "type": "cookie_missing_flag",
            "flag": "secure",
        },
        "what_it_is": "A flag that forces the cookie to only be transmitted over encrypted HTTPS connections.",
        "how_it_happens": "Developers often disable the Secure flag on localhost (since localhost is HTTP) and forget to re-enable it when pushing to production.",
        "risk": "Cookies are sent over unencrypted HTTP connections — attackers on the same network can intercept session tokens",
        "fixes": {
            "Express": {
                "file": "server.js",
                "code": """res.cookie('session', token, {
  secure: true,
  httpOnly: true,
  sameSite: 'strict'
});""",
            },
        },
        "time_to_fix": "5 minutes",
    },

    # ━━━ PERFORMANCE Issues ━━━
    {
        "id": "PERF-001",
        "title": "No Compression (gzip/Brotli) Detected",
        "category": "performance",
        "severity": "high",
        "prevalence": 50,
        "check": {
            "type": "no_compression",
        },
        "what_it_is": "Servers can zip up HTML, CSS, and JS files on the fly before sending them to the browser, significantly reducing transfer size.",
        "how_it_happens": "Not enabled by default on unmanaged VPS environments (raw Nginx/Apache) or custom Node.js/Python servers.",
        "risk": "Users are downloading up to 70% more data than necessary, causing slow page loads especially on mobile",
        "fixes": {
            "Nginx": {
                "file": "nginx.conf",
                "code": """gzip on;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml text/javascript;
gzip_min_length 1000;
gzip_comp_level 6;""",
            },
            "Vercel": {
                "file": "vercel.json",
                "code": "Compression is automatic on Vercel — no action needed",
            },
            "Express": {
                "file": "server.js",
                "code": """const compression = require('compression');
app.use(compression());""",
            },
        },
        "time_to_fix": "10 minutes",
    },
    {
        "id": "PERF-002",
        "title": "Slow Time to First Byte (TTFB)",
        "category": "performance",
        "severity": "high",
        "prevalence": 30,
        "check": {
            "type": "slow_ttfb",
            "threshold_ms": 1000,
        },
        "what_it_is": "The time it takes for a user's browser to receive the very first byte of data from your server after requesting a page.",
        "how_it_happens": "Caused by heavy database queries on the server side, lacking server-side caching, or simply hosting the server physically far away from the user (no CDN).",
        "risk": "Users wait too long before seeing any content — 53% of mobile users abandon sites that take over 3 seconds to load",
        "fixes": {
            "General": {
                "file": "server config",
                "code": """Consider:
1. Use a CDN (Cloudflare, Fastly)
2. Enable server-side caching
3. Optimize database queries
4. Use connection pooling
5. Reduce server-side computation""",
            },
        },
        "time_to_fix": "1-4 hours",
    },
    {
        "id": "PERF-003",
        "title": "No Cache Headers Configured",
        "category": "performance",
        "severity": "high",
        "prevalence": 45,
        "check": {
            "type": "no_caching",
        },
        "what_it_is": "Cache-Control headers tell the browser how long it is allowed to save static files (like images or CSS) on the user's hard drive.",
        "how_it_happens": "Custom servers don't emit caching headers by default. Browsers default to not caching or guessing, resulting in redundant downloads.",
        "risk": "Browsers re-download all resources on every visit instead of using cached versions — wastes bandwidth and slows repeat visits",
        "fixes": {
            "Nginx": {
                "file": "nginx.conf",
                "code": """location ~* \\.(js|css|png|jpg|jpeg|gif|svg|ico|woff2)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}""",
            },
            "Next.js": {
                "file": "next.config.js",
                "code": """// Next.js automatically handles caching for static assets
// For API routes:
res.setHeader('Cache-Control', 's-maxage=3600, stale-while-revalidate');""",
            },
        },
        "time_to_fix": "15 minutes",
    },
    {
        "id": "PERF-004",
        "title": "Large Page Size (Over 3MB)",
        "category": "performance",
        "severity": "high",
        "prevalence": 25,
        "check": {
            "type": "large_page_size",
            "threshold_bytes": 3_000_000,
        },
        "what_it_is": "The total uncompressed size of all HTML, CSS, JavaScript, and images required to load your webpage.",
        "how_it_happens": "Usually caused by unoptimized images, giant bundled JavaScript libraries (like bundling entire lodash or moment.js), and lack of lazy-loading.",
        "risk": "Large pages consume excessive bandwidth and load slowly — especially on mobile networks",
        "fixes": {
            "General": {
                "file": "various",
                "code": """Optimize your assets:
1. Compress images (use WebP/AVIF format)
2. Lazy load images below the fold
3. Minify CSS and JavaScript
4. Remove unused code (tree-shaking)
5. Use font-display: swap for web fonts""",
            },
        },
        "time_to_fix": "1-2 hours",
    },
    {
        "id": "PERF-005",
        "title": "Not Using HTTP/2",
        "category": "performance",
        "severity": "medium",
        "prevalence": 20,
        "check": {
            "type": "not_http2",
        },
        "what_it_is": "HTTP/2 is a major revision to the internet protocol that allows multiple files to be downloaded at the exact same time over a single connection.",
        "how_it_happens": "Older server configurations default to HTTP/1.1. It requires specific configuration or a modern CDN layer to enable HTTP/2.",
        "risk": "HTTP/1.1 loads resources sequentially — HTTP/2 multiplexing loads multiple files simultaneously for faster page loads",
        "fixes": {
            "Nginx": {
                "file": "nginx.conf",
                "code": """server {
    listen 443 ssl http2;
    # ...
}""",
            },
        },
        "time_to_fix": "15 minutes",
    },
    {
        "id": "PERF-006",
        "title": "Too Many Redirects",
        "category": "performance",
        "severity": "medium",
        "prevalence": 15,
        "check": {
            "type": "too_many_redirects",
            "threshold": 2,
        },
        "what_it_is": "When a user requests a URL, the server tells them to go to another URL. A chain of multiple redirects wastes time.",
        "how_it_happens": "Common with bad routing logic, like bouncing a user from `http://domain.com` -> `https://domain.com` -> `https://www.domain.com`.",
        "risk": "Each redirect adds 100-500ms of latency — unnecessary redirects slow down the user experience",
        "fixes": {
            "General": {
                "file": "server config",
                "code": """Reduce redirects:
1. Link directly to final URLs
2. Remove unnecessary HTTP→HTTPS→www chains
3. Update old URLs in your code""",
            },
        },
        "time_to_fix": "15 minutes",
    },
    {
        "id": "PERF-007",
        "title": "No Resource Preconnect Hints",
        "category": "performance",
        "severity": "low",
        "prevalence": 55,
        "check": {
            "type": "no_preconnect",
        },
        "what_it_is": "Preconnect hints tell the browser to proactively establish a connection to an external domain (like a font server or CDN) before it actually needs it.",
        "how_it_happens": "Developers often just drop `<script>` or `<link>` tags for external resources without adding the associated `<link rel='preconnect'>` optimization.",
        "risk": "Browser doesn't start connecting to critical third-party domains until it discovers them in HTML — preconnect saves 100-300ms",
        "fixes": {
            "HTML": {
                "file": "index.html / _document.tsx",
                "code": """<head>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://cdn.example.com" crossorigin>
</head>""",
            },
        },
        "time_to_fix": "5 minutes",
    },

    # ━━━ DNS / EMAIL SECURITY ━━━
    {
        "id": "DNS-001",
        "title": "No SPF Record Found",
        "category": "security",
        "severity": "medium",
        "prevalence": 40,
        "check": {
            "type": "no_spf",
        },
        "what_it_is": "Sender Policy Framework (SPF) is a DNS record that lists exactly which servers are allowed to send emails on behalf of your domain.",
        "how_it_happens": "When buying a domain, no email rules are configured by default. Unless you setup GSuite, AWS SES, or similar, and add the records, anyone can spoof your email.",
        "risk": "Anyone can send emails pretending to be from your domain — used in phishing attacks",
        "fixes": {
            "DNS": {
                "file": "DNS TXT Record",
                "code": 'Add TXT record: v=spf1 include:_spf.google.com ~all',
            },
        },
        "time_to_fix": "10 minutes",
    },
    {
        "id": "DNS-002",
        "title": "No DMARC Record Found",
        "category": "security",
        "severity": "medium",
        "prevalence": 55,
        "check": {
            "type": "no_dmarc",
        },
        "what_it_is": "DMARC works with SPF to tell email providers (like Gmail) exactly what to do if an email fails authentication (e.g., send it to spam).",
        "how_it_happens": "DMARC is an advanced email security standard. Most domains don't set it up because it requires generating a specific TXT record for `_dmarc`.",
        "risk": "Without DMARC, email providers can't verify if emails from your domain are legitimate — phishing emails may reach inboxes",
        "fixes": {
            "DNS": {
                "file": "DNS TXT Record",
                "code": 'Add TXT record at _dmarc.yourdomain.com:\nv=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com',
            },
        },
        "time_to_fix": "10 minutes",
    },
    {
        "id": "DNS-003",
        "title": "No IPv6 Support (AAAA Records)",
        "category": "best-practice",
        "severity": "low",
        "prevalence": 50,
        "check": {
            "type": "no_ipv6",
        },
        "what_it_is": "IPv6 is the modern standard for IP addresses. An AAAA DNS record points your domain to an IPv6 server.",
        "how_it_happens": "Many older hosting providers and VPS instances only allocate IPv4 addresses by default.",
        "risk": "Growing number of users on IPv6-only networks may have connectivity issues",
        "fixes": {
            "General": {
                "file": "DNS Records",
                "code": "Add AAAA record pointing to your server's IPv6 address",
            },
        },
        "time_to_fix": "15 minutes",
    },

    # ━━━ BEST PRACTICES ━━━
    {
        "id": "BP-001",
        "title": "Using Gzip Instead of Brotli",
        "category": "best-practice",
        "severity": "low",
        "prevalence": 40,
        "check": {
            "type": "gzip_not_brotli",
        },
        "what_it_is": "Brotli is a modern compression algorithm developed by Google that compresses text files better than the older gzip standard.",
        "how_it_happens": "Most servers default to gzip because it has existed for decades. Brotli requires modern server modules (like ngx_brotli).",
        "risk": "Brotli compression is 15-25% more efficient than Gzip — your users are downloading more data than necessary",
        "fixes": {
            "Nginx": {
                "file": "nginx.conf",
                "code": """# Install ngx_brotli module first
brotli on;
brotli_types text/plain text/css application/json application/javascript;
brotli_comp_level 6;""",
            },
        },
        "time_to_fix": "30 minutes",
    },
    
    # ━━━ SEO & ACCESSIBILITY ━━━
    {
        "id": "SEO-001",
        "title": "Missing OpenGraph (Social) Image",
        "category": "best-practice",
        "severity": "medium",
        "prevalence": 65,
        "check": {
            "type": "missing_og_image",
        },
        "what_it_is": "OpenGraph images are the preview thumbnails that appear when someone shares your website link on platforms like Twitter, Discord, Slack, or iMessage.",
        "how_it_happens": "Developers often focus only on the visual website and forget to add the hidden `<meta property='og:image'>` tag in the document head.",
        "risk": "Without a preview image, links shared on social media look broken or unappealing, severely hurting click-through rates.",
        "fixes": {
            "Next.js": {
                "file": "app/layout.tsx",
                "code": """export const metadata = {
  openGraph: {
    images: ['/og-image.jpg'],
  },
};""",
            },
            "HTML": {
                "file": "index.html",
                "code": """<head>
  <meta property="og:image" content="https://yourdomain.com/og-image.jpg">
  <meta name="twitter:card" content="summary_large_image">
</head>""",
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "SEO-002",
        "title": "Missing Meta Description",
        "category": "best-practice",
        "severity": "medium",
        "prevalence": 45,
        "check": {
            "type": "missing_meta_desc",
        },
        "what_it_is": "The meta description is the short snippet of text that appears under your website's title in Google search results.",
        "how_it_happens": "Usually forgotten during rapid development. If missing, Google will randomly scrape text from your page to show in search results, which often looks terrible.",
        "risk": "Poor search engine appearance leads to lower SEO rankings and significantly fewer clicks from Google.",
        "fixes": {
            "Next.js": {
                "file": "app/layout.tsx",
                "code": """export const metadata = {
  description: 'Your compelling site description here.',
};""",
            },
            "HTML": {
                "file": "index.html",
                "code": """<head>
  <meta name="description" content="Your compelling site description here.">
</head>""",
            },
        },
        "time_to_fix": "5 minutes",
    },
    {
        "id": "A11Y-001",
        "title": "Images Missing Alt Text",
        "category": "best-practice",
        "severity": "high",
        "prevalence": 80,
        "check": {
            "type": "missing_alt_text",
        },
        "what_it_is": "The `alt` attribute on an image provides a text alternative for visually impaired users who use screen readers to browse the web.",
        "how_it_happens": "Developers frequently add `<img>` tags rapidly without stopping to write descriptive alt text. It's the most common accessibility failure on the web.",
        "risk": "Visually impaired users cannot understand your content, and you may be subject to ADA compliance lawsuits in some jurisdictions.",
        "fixes": {
            "HTML": {
                "file": "components",
                "code": """<!-- Bad -->
<img src="/logo.png">

<!-- Good -->
<img src="/logo.png" alt="SiteX Company Logo">""",
            },
        },
        "time_to_fix": "20 minutes",
    },
]
