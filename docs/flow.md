```mermaid
flowchart TD
    A[User] -->|1. Send login credentials| B[Server]
    B -->|2. Verify credentials| C[Database]
    C -->|3. Return valid user| B
    B -->|4. Create session and store session_id-user_id| D[Session Store]
    B -->|5. Send session_id cookie| E[Browser]
    E -->|6. Include cookie in each request| B
    B -->|7. Validate session_id| F[Protected Resource]
    F -->|Access granted if valid| A
```
