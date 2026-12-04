# DocuMind Product Landing Page

A responsive product-marketing landing page concept for the **Domain-Specific RAG Assistant** project in this repository.

## Preview locally

No build tools or package installation are required.

1. Open `index.html` in a browser, or run a local static server from this directory:
   ```bash
   python -m http.server 8000
   ```
2. Visit `http://localhost:8000`.

## Features

- Responsive desktop and mobile layouts
- Semantic HTML sections and accessible navigation
- SEO title, meta description, theme color, and SoftwareApplication JSON-LD
- Product UI illustration built with HTML and CSS
- Scroll reveal interactions using IntersectionObserver
- Mobile navigation toggle
- FAQ accordion using native `details` and `summary`
- Client-side email validation for a clearly labelled demo form
- Reduced-motion support

## Project structure

- `index.html` — page structure, content, and metadata
- `styles.css` — responsive layout, visual system, and animations
- `script.js` — navigation, reveal behavior, and demo form validation

## Implementation notes

This is a custom-coded frontend prototype, not a Webflow export. The request form is intentionally frontend-only: it does not send or store submitted email addresses. Production deployment would require a consent-aware form endpoint, analytics configuration, performance testing, and review of privacy/security requirements.

## Skills demonstrated

Responsive layout, semantic HTML, CSS design systems, JavaScript DOM interactions, accessibility basics, technical SEO foundations, structured data, and conversion-oriented page structure.