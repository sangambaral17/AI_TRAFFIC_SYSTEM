# Command Center Design System
**Version 1.0 | Phase-2A | National Emergency & Traffic Coordination Platform**

---

## Design Philosophy

> **Authority over flash. Clarity over cleverness.**

This design system serves mission-critical government infrastructure. Every design decision must communicate:
- **Trust** - Reliable, professional, institutional
- **Clarity** - Readable under stress, zero ambiguity
- **Authority** - Confident, premium, government-grade

---

## Color System

### Background Hierarchy
```typescript
background: {
  base: 'hsl(240, 15%, 6%)',      // Deep charcoal foundation
  elevated: 'hsl(240, 12%, 10%)',  // Raised surfaces
  panel: 'hsl(240, 10%, 14%)',     // Glass panels
}
```

### Authority Palette (Primary Actions)
```typescript
authority: {
  primary: 'hsl(220, 90%, 56%)',   // Command blue (sapphire)
  secondary: 'hsl(210, 20%, 85%)', // Platinum silver
  accent: 'hsl(45, 100%, 65%)',    // Authority gold (sparingly)
}
```

### Status System (Semantic)
```typescript
status: {
  critical: 'hsl(0, 84%, 60%)',    // Emergency red
  warning: 'hsl(38, 92%, 50%)',    // Alert amber
  active: 'hsl(160, 84%, 39%)',    // Active green
  info: 'hsl(199, 89%, 48%)',      // Information blue
  neutral: 'hsl(210, 10%, 60%)',   // Inactive gray
}
```

### Usage Rules
- **Background**: 90% of interface
- **Authority colors**: CTAs, primary navigation, key metrics
- **Status colors**: Incident severity, resource states only
- **Gold accent**: Reserved for critical alerts, VIP markers

---

## Typography

### Font Stack
```css
--font-display: 'Inter', -apple-system, sans-serif;
--font-body: 'Inter', -apple-system, sans-serif;
--font-mono: 'JetBrains Mono', 'Courier New', monospace;
```

### Hierarchy
| Level | Size | Weight | Use Case |
|-------|------|--------|----------|
| Display | 48px | 900 | Page titles, hero numbers |
| H1 | 32px | 700 | Section headers |
| H2 | 24px | 600 | Card titles |
| H3 | 18px | 600 | Subsections |
| Body | 16px | 400 | Primary content |
| Caption | 14px | 500 | Labels, metadata |
| Mono | 14px | 400 | IDs, timestamps |

### Rules
- **Line height**: 1.5 for body, 1.2 for headings
- **Letter spacing**: -0.02em for display, 0 for body
- **Never use**: Comic Sans, decorative fonts, script fonts

---

## Spacing System

```typescript
spacing: {
  xs: '4px',   // Tight grouping
  sm: '8px',   // Related items
  md: '16px',  // Default gap
  lg: '24px',  // Section spacing
  xl: '32px',  // Major sections
  '2xl': '48px', // Page sections
}
```

---

## Component Patterns

### Glass Cards (Primary Surface)
```css
.glass-card {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}
```

### Elevated Panels (Modal, Dropdown)
```css
.glass-elevated {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(24px) saturate(200%);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
  box-shadow: 
    0 12px 48px rgba(0, 0, 0, 0.5),
    0 0 0 1px rgba(255, 255, 255, 0.05);
}
```

### Buttons
- **Primary**: Solid sapphire, white text, subtle glow on hover
- **Secondary**: Glass with border, hover lift
- **Danger**: Solid red, white text, no glow
- **Ghost**: Transparent, border on hover

---

## Motion Principles

### Rules
1. **Purposeful only** - Motion must communicate state change
2. **Subtle** - Never distracting or playful
3. **Fast** - 150-300ms for most transitions
4. **Easing**: `cubic-bezier(0.4, 0, 0.2, 1)` (ease-out)

### Allowed Animations
- ✅ Fade in/out (opacity)
- ✅ Slide panels (transform: translateX)
- ✅ Scale buttons on hover (1.02x max)
- ✅ Pulse critical alerts (opacity 0.8-1.0)
- ✅ Skeleton shimmer (loading states)

### Forbidden
- ❌ Bouncing
- ❌ Spinning (except loading spinners)
- ❌ Confetti or celebration effects
- ❌ Parallax scrolling
- ❌ Auto-playing carousels

---

## Accessibility Standards

### WCAG 2.1 AA Compliance
- **Contrast ratio**: Minimum 4.5:1 for text
- **Focus indicators**: 2px solid ring, high contrast
- **Keyboard navigation**: All interactive elements
- **Screen readers**: Semantic HTML, ARIA labels
- **Motion**: Respect `prefers-reduced-motion`

### Color Blindness
- Never rely on color alone
- Use icons + text labels
- Test with color blindness simulators

---

## Grid System

### Dashboard Layout
```
┌─────────────────────────────────────┐
│ Header (64px fixed)                 │
├─────────────────────────────────────┤
│ Sidebar │ Main Content              │
│ (240px) │ (12-column grid)          │
│         │                           │
│         │                           │
└─────────────────────────────────────┘
```

### Breakpoints
```typescript
breakpoints: {
  sm: '640px',   // Mobile landscape
  md: '768px',   // Tablet
  lg: '1024px',  // Desktop
  xl: '1280px',  // Large desktop
  '2xl': '1536px', // Command center displays
}
```

---

## Performance Guidelines

### Targets
- **First Contentful Paint**: < 1.5s
- **Time to Interactive**: < 3s
- **Lighthouse Score**: > 90
- **Bundle Size**: < 300KB (gzipped)

### Optimization Rules
- Server Components by default
- Client Components only for interactivity
- Dynamic imports for heavy components
- Image optimization (WebP, lazy loading)
- Code splitting by route

---

## Component Inventory

### Core Components (Required)
- [ ] Button (primary, secondary, danger, ghost)
- [ ] Card (glass, elevated)
- [ ] Badge (status indicators)
- [ ] Input (text, select, date)
- [ ] Table (sortable, filterable)
- [ ] Modal (overlay, drawer)
- [ ] Tooltip
- [ ] Loading (spinner, skeleton)

### Dashboard Components
- [ ] KPI Card (metric display)
- [ ] Stat Counter (animated numbers)
- [ ] Timeline (incident history)
- [ ] Map Container (Mapbox wrapper)
- [ ] Resource Card (status, location)
- [ ] Incident Card (severity, details)

---

## Documentation Standards

Every component must include:
1. **Purpose** - What problem it solves
2. **Usage** - Code examples
3. **Props** - TypeScript interface
4. **Accessibility** - ARIA notes
5. **Do's and Don'ts** - Visual examples

---

**END OF DESIGN SYSTEM v1.0**
