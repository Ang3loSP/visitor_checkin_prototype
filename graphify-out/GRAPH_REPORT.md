# Graph Report - visitor_checkin_prototype  (2026-09-20)

## Corpus Check
- Corpus is ~1,451 words - fits in a single context window. You may not need a graph.

## Summary
- 38 nodes · 48 edges · 10 communities (7 shown, 3 thin omitted)
- Extraction: 60% EXTRACTED · 40% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Check-in Form Flow
- Admin & JSON API
- Backend Imports
- Admin Dashboard UI
- Index Route
- Check-in Validation
- Tech Stack
- Admin Route
- Visitors API Route
- Check-in Route

## God Nodes (most connected - your core abstractions)
1. `Visitor check-in form (POST to /checkin)` - 11 edges
2. `Validation rules` - 6 edges
3. `Admin dashboard page` - 6 edges
4. `Check-in confirmation page` - 4 edges
5. `Visitor check-in log table` - 4 edges
6. `index()` - 3 edges
7. `checkin()` - 3 edges
8. `admin()` - 3 edges
9. `api_visitors()` - 3 edges
10. `POST /checkin route (validate & save visitor)` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Visitor check-in log table` --semantically_similar_to--> `GET /api/visitors route (visitor records as JSON)`  [INFERRED] [semantically similar]
  templates/admin.html → README.md
- `Validation rules` --references--> `Full Name input field`  [INFERRED]
  README.md → templates/index.html
- `Validation rules` --references--> `Person to Visit select field`  [INFERRED]
  README.md → templates/index.html
- `Validation rules` --references--> `Phone Number input field`  [INFERRED]
  README.md → templates/index.html
- `Validation rules` --references--> `Reason for Visit textarea`  [INFERRED]
  README.md → templates/index.html

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Check-in submission flow** — templates_index_checkin_form, templates_success_confirmation_page, templates_admin_dashboard, readme_route_checkin [INFERRED 0.85]
- **Shared visitor record structure (full_name, phone_number, person_to_visit, reason_for_visit, check_in_time, id)** — templates_index_checkin_form, templates_success_visitor_details, templates_admin_visitor_table, readme_validation_rules [INFERRED 0.85]

## Communities (10 total, 3 thin omitted)

### Community 0 - "Check-in Form Flow"
Cohesion: 0.33
Nodes (10): GET / route (displays check-in form), Jinja2 templating (via render_template), Validation rules, Visitor check-in form (POST to /checkin), Full Name input field, Person to Visit select field, Phone Number input field, Reason for Visit textarea (+2 more)

### Community 1 - "Admin & JSON API"
Cohesion: 0.50
Nodes (5): Admin dashboard feature, In-memory Python list storage, JSON API endpoint /api/visitors, GET /api/visitors route (visitor records as JSON), Visitor check-in log table

### Community 2 - "Backend Imports"
Cohesion: 0.50
Nodes (3): datetime, flask, re

### Community 3 - "Admin Dashboard UI"
Cohesion: 0.50
Nodes (4): GET /admin route (admin dashboard), Admin dashboard page, Empty state (no visitors yet), Print report & refresh buttons

### Community 4 - "Index Route"
Cohesion: 0.67
Nodes (3): index(), Home page - Check-in form, route

### Community 5 - "Check-in Validation"
Cohesion: 0.67
Nodes (3): POST /checkin route (validate & save visitor), Server-side validation, Error messages display

### Community 6 - "Tech Stack"
Cohesion: 0.67
Nodes (3): Backend: Python 3 & Flask 2.3.2, Visitor Check-In System (Prototype), Flask 2.3.2 dependency

## Knowledge Gaps
- **9 isolated node(s):** `Visitor Check-In System (Prototype)`, `Admin dashboard feature`, `JSON API endpoint /api/visitors`, `GET / route (displays check-in form)`, `GET /admin route (admin dashboard)` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 16 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Visitor check-in form (POST to /checkin)` connect `Check-in Form Flow` to `Admin & JSON API`, `Admin Dashboard UI`, `Check-in Validation`?**
  _High betweenness centrality (0.237) - this node is a cross-community bridge._
- **Why does `Visitor check-in log table` connect `Admin & JSON API` to `Check-in Form Flow`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Why does `Admin dashboard page` connect `Admin Dashboard UI` to `Check-in Form Flow`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Visitor check-in form (POST to /checkin)` (e.g. with `Jinja2 templating (via render_template)` and `Visitor check-in log table`) actually correct?**
  _`Visitor check-in form (POST to /checkin)` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `Validation rules` (e.g. with `Full Name input field` and `Person to Visit select field`) actually correct?**
  _`Validation rules` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Check-in confirmation page` (e.g. with `Jinja2 templating (via render_template)` and `Visitor check-in form (POST to /checkin)`) actually correct?**
  _`Check-in confirmation page` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Visitor Check-In System (Prototype)`, `Admin dashboard feature`, `JSON API endpoint /api/visitors` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._