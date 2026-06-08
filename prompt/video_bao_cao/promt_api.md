## DevZone Project Context

**Project**: ERP Agent
**Project ID**: NTUtwfficyz5iGVw
**API Key**: f198ef91ac4d07059ddd765a71315d62
**Base URL**: https://api.devzone.vietnix.dev

### Authentication
All API requests require header:
```
X-API-Key: f198ef91ac4d07059ddd765a71315d62
```

### Available Endpoints

---

#### Documents

**`GET /workspace/projects/NTUtwfficyz5iGVw/documents`** — List documents
Query params:
- `page` (number, default: 1)
- `limit` (number, default: 25)
- `search` (string, optional) — search by title/content
- `sorts` (string, optional) — e.g. `-createdAt`, `name`
- `type` (string, optional) — filter by type: `epic`, `user-story`, `doc`, `mindmap`
- `parentId` (string, optional) — filter by parent document

**`GET /workspace/projects/NTUtwfficyz5iGVw/documents/:id`** — Get document detail

**`POST /workspace/projects/NTUtwfficyz5iGVw/documents`** — Create document
Body (JSON):
```json
{
  "title": "string (required)",
  "type": "epic | user-story | doc | mindmap (required)",
  "content": "string (optional)",
  "parentId": "string (optional)",
  "position": "number (optional)"
}
```

**`PUT /workspace/projects/NTUtwfficyz5iGVw/documents/:id`** — Update document
Body (JSON): same as create, all fields optional

**`DELETE /workspace/projects/NTUtwfficyz5iGVw/documents/:id`** — Delete document

---

#### Tasks

**`GET /workspace/projects/NTUtwfficyz5iGVw/tasks`** — List tasks
Query params:
- `page` (number, default: 1)
- `limit` (number, default: 25)
- `search` (string, optional)
- `sorts` (string, optional) — e.g. `-createdAt`, `position`
- `status` (string, optional) — `draft`, `todo`, `doing`, `pending`, `done`, `archived`
- `assigneeId` (string, optional)
- `documentId` (string, optional) — filter tasks by document

**`GET /workspace/projects/NTUtwfficyz5iGVw/tasks/:id`** — Get task detail

**`POST /workspace/projects/NTUtwfficyz5iGVw/tasks`** — Create task
Body (JSON):
```json
{
  "title": "string (required)",
  "description": "string (optional)",
  "status": "draft | todo | doing | pending | done (optional, default: draft)",
  "documentId": "string (optional) — link to a document",
  "position": "number (optional)"
}
```

**`PUT /workspace/projects/NTUtwfficyz5iGVw/tasks/:id`** — Update task
Body (JSON):
```json
{
  "title": "string (optional)",
  "description": "string (optional)",
  "status": "draft | todo | doing | pending | done | archived (optional)",
  "assigneeId": "string (optional)",
  "documentId": "string (optional)",
  "checklist": [{ "id": "string", "title": "string", "done": false }]
}
```

**`DELETE /workspace/projects/NTUtwfficyz5iGVw/tasks/:id`** — Delete task

---

#### Messages (on tasks)

**`GET /workspace/projects/NTUtwfficyz5iGVw/tasks/:taskId/messages`** — List messages
Query params:
- `page` (number, default: 1)
- `limit` (number, default: 25)
- `sorts` (string, optional)

**`POST /workspace/projects/NTUtwfficyz5iGVw/tasks/:taskId/messages`** — Send message
Body (JSON):
```json
{
  "content": "string (required)",
  "type": "number (optional, default: 0) — 0=default, 1=reply",
  "referenceId": "string (optional) — reply to message id"
}
```
