# Industrial Knowledge Graph Assistant

A standalone React frontend for the Industrial Knowledge Graph Assistant. The app provides a modern chat interface for asking questions about machines, failures, sensors, maintenance history, SOPs, and related industrial knowledge.

## Tech Stack

- React 19
- TypeScript
- Vite
- TanStack Start
- TanStack Router
- TanStack Query
- Tailwind CSS v4
- Radix UI
- Lucide React
- Sonner
- Axios

## What This Frontend Does

This project is the presentation layer of the application. It is responsible for:

- User interface and layout
- Navigation and routing
- Client-side state management
- Displaying chat responses and structured data
- Calling backend APIs through the services layer

It does not contain GraphRAG, Neo4j, AI orchestration, or other business logic.

## Project Structure

```text
src/
├── components/        Reusable UI components
├── hooks/             Custom React hooks
├── lib/               Shared utilities and helper logic
├── routes/            File-based application pages
├── services/          Backend API integration layer
├── utils/             Generic utility helpers
├── router.tsx         Router setup
├── routeTree.gen.ts   Auto-generated route tree
├── server.ts          Server entry
├── start.ts           TanStack Start entry
└── styles.css         Global styles
```

## Run Locally

### 1. Install dependencies

```bash
npm install
```

### 2. Start the development server

```bash
npm run dev
```

The app will start in the browser, usually at `http://127.0.0.1:5173/` or the Vite URL shown in the terminal.

### 3. Build for production

```bash
npm run build
```

### 4. Preview the production build

```bash
npm run preview
```

## Available Scripts

- `npm run dev` - Start the Vite development server
- `npm run build` - Create a production build
- `npm run build:dev` - Build using development mode
- `npm run preview` - Preview the production build
- `npm run lint` - Run ESLint
- `npm run format` - Format the project with Prettier

## Backend Integration

The frontend is designed so that all backend communication should go through `src/services/`.

By default the app calls `/api` on the current origin, which lets the Vite dev server proxy requests to FastAPI during local development.

If you need to point at a remote backend, set `VITE_API_URL` to either the backend root such as `http://localhost:8000` or the API prefix such as `http://localhost:8000/api`.

Expected API examples include:

- `POST /api/query` - Send a chat question
- `GET /api/health` - Check backend health
- `GET /api/stats` - Retrieve statistics
- `GET /api/history` - Load previous conversations
- `GET /api/examples` - Load example questions
- `GET /api/metrics` - Retrieve metrics
- `POST /api/cypher` - Execute Cypher queries
- `POST /api/upload` - Upload files

## Notes

- Routes are file-based under `src/routes/`.
- `routeTree.gen.ts` is generated and should not be edited manually.
- The UI is intentionally separated from backend logic to keep the app maintainable and easy to extend.
