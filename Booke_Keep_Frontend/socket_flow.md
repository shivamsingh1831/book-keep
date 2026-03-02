# Socket Communication Flow (Backend & Frontend)

This document explains how socket communication flows between the backend and frontend in this project, focusing on real-time invoice status updates.

---

## Backend (Python/FastAPI)

**Socket Server Setup:**
- The backend uses `python-socketio` to create an async Socket.IO server (`sio` in `app/socketio_server.py`).

**Socket Event Handlers:**
- Defined in `app/sockets/socket.py`:
  - `connect`: Authenticates the user using a JWT token from the query string. If valid, saves the session ID and emits a `connected` event to the client.
  - `disconnect`: Removes the session ID when a user disconnects.
  - `emit_to_socket`: Emits a `status_update` event to a specific user (using their session ID) with invoice processing status or error information.
  - `emit_to_all`: Emits status updates to all relevant users during invoice processing.

**Typical Flow:**
1. Client connects to the backend via Socket.IO, sending an access token for authentication.
2. Backend validates the token and stores the session ID.
3. During invoice processing, the backend emits `status_update` events to the client(s) with progress or error details.

---

## Frontend (React/TypeScript)

**Socket Client Setup:**
- The frontend uses `socket.io-client`.
- The main context is in `src/Components/Cells/Socket/SocketContext.tsx`:
  - `SocketProvider` creates a socket connection to the backend, passing the access token in the query string.
  - The socket instance is provided to the rest of the app via React Context.

**Usage in Components:**
- In `src/Components/Molecules/InvoiceList/InvoiceList.tsx`:
  - The component uses `useSocket()` to access the socket instance.
  - Registers a listener for the `status_update` event:
    ```ts
    socket.on('status_update', handleStatusUpdate);
    ```
  - When a `status_update` event is received, the handler updates the UI with the latest invoice status and shows notifications for errors or duplicates.

**Typical Flow:**
1. The frontend connects to the backend via Socket.IO when the app loads (if the user is authenticated).
2. The frontend listens for `status_update` events.
3. When a `status_update` is received, the UI updates the invoice list and shows relevant notifications.

---

## Sequence Diagram

```
Frontend (React)         Backend (FastAPI/Python)
      |                          |
      |--- connect (token) ----->|
      |<--- connected ---------- |
      |                          |
      |<-- status_update ------- |
      |   (progress/errors)      |
      |                          |
```

---

## Summary
- **Backend:** Emits real-time status updates via Socket.IO events.
- **Frontend:** Listens for these events and updates the UI accordingly.
- **Main event:** `status_update` (for invoice processing progress/errors).

For more details, see:
- Backend: `app/socketio_server.py`, `app/sockets/socket.py`
- Frontend: `src/Components/Cells/Socket/SocketContext.tsx`, `src/Components/Molecules/InvoiceList/InvoiceList.tsx`
