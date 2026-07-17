# Industrial Knowledge Graph Assistant - Frontend Documentation

## Overview

The frontend is developed using React, TypeScript, and Vite, and provides a modern chat-style interface for interacting with the Industrial Knowledge Graph.

The frontend is responsible only for:

- User interface
- User interactions
- Navigation
- State management
- Displaying responses
- Calling backend APIs

It does not contain GraphRAG, Neo4j, AI, or business logic.

## Project Structure

```text
src/
│
├── components/        # Reusable UI components
├── hooks/             # Custom React hooks
├── lib/               # Utility libraries and shared logic
├── routes/            # Application pages
├── services/          # Backend API integration
├── utils/             # Helper functions
│
├── router.tsx         # Route configuration
├── routeTree.gen.ts   # Auto-generated routing file
├── server.ts
├── start.ts
└── styles.css
```

## Folder Description

### components/

Contains reusable UI components such as:

- Sidebar
- Chat window
- Chat input
- Chat message
- Settings components
- Profile components
- Dialogs
- Buttons
- Cards

These components should only handle UI and should not directly communicate with the backend.

### routes/

Contains all application pages.

Examples:

- Chat page
- Settings page
- Profile page
- Login page
- Signup page

Each page is responsible for rendering the UI and invoking API methods from the `services` folder.

### services/

This is the main backend integration layer.

All HTTP requests should be implemented here.

Examples:

- Send chat query
- Fetch history
- Upload files
- Health check
- Fetch metrics

No component should directly use fetch or axios.

Component -> services -> Backend API

This keeps backend communication centralized and easy to maintain.

### hooks/

Contains reusable React hooks.

Examples:

- useTheme()
- useChat()
- useSettings()
- useLocalStorage()

Business logic reused across components should be placed here.

### lib/

Shared libraries and helper logic.

Examples:

- API configuration
- Constants
- Markdown helpers
- Utility wrappers

### utils/

General utility and helper functions.

Examples:

- Date formatting
- Text formatting
- Validation
- String utilities

## Backend Integration Points

The frontend is designed so that all backend communication happens through the services layer.

### Chat Query

Purpose: Send the user's question to the backend.

Frontend flow:

Chat Input -> Chat Page -> services -> POST /api/query

Expected request:

```json
{
  "question": "User Question"
}
```

Expected response:

```json
{
  "question": "...",
  "answer": "...",
  "cypher": "...",
  "records": [],
  "execution_time": 0.85
}
```

The response should then be rendered in the chat window.

### Health Check

Endpoint: `GET /api/health`

Purpose: Check if the backend is online. This can be used to update connection status indicators.

### Statistics

Endpoint: `GET /api/stats`

Purpose: Retrieve Knowledge Graph statistics. These can be displayed in a dashboard or analytics view.

### Chat History

Endpoint: `GET /api/history`

Purpose: Load previous conversations. The current frontend supports multiple chats in memory, and this endpoint can later make history persistent.

### Example Questions

Endpoint: `GET /api/examples`

Purpose: Load suggested questions for the empty chat screen.

### Metrics

Endpoint: `GET /api/metrics`

Purpose: Retrieve backend metrics such as total queries and average response time.

### Execute Cypher

Endpoint: `POST /api/cypher`

Purpose: Execute custom Cypher queries for advanced users or debugging.

### Upload Files

Endpoint: `POST /api/upload`

Purpose: Upload manuals, SOPs, reports, or other documents for future processing.

## Current Frontend Flow

User -> Chat Input -> Chat Page -> services -> Backend API -> Receive Response -> Display Chat Response

## Future Backend Integration

The frontend is designed so additional backend features can be integrated without major UI changes.

Future integrations may include:

- Persistent chat history
- Authentication
- User profiles
- Dashboard statistics
- Health monitoring
- File uploads
- Graph visualization

Since all API communication is centralized in the services layer, these features can be added without modifying individual UI components.

## Summary

The frontend follows a modular architecture where:

- components/ -> UI only
- routes/ -> Page-level rendering
- hooks/ -> Reusable state and logic
- lib/ -> Shared utilities
- utils/ -> Helper functions
- services/ -> Single integration point for all backend APIs

This separation keeps the UI independent and makes backend functionality easy to add or update later.
