# Authentication Flow

Welcome to the authentication documentation for the Healthcare Backend. This guide outlines how user identity and access are managed within our system. We utilize JSON Web Tokens (JWT) for stateless authentication.

## Registration Flow

When a new user signs up, the system validates their credentials (ensuring strict password requirements and email uniqueness) before securely hashing the password and storing the user record.

```mermaid
sequenceDiagram
    participant Client
    participant RegisterView
    participant RegisterSerializer
    participant AuthService
    participant Database

    Client->>RegisterView: POST /api/auth/register/ (email, password)
    RegisterView->>RegisterSerializer: Validate input
    RegisterSerializer-->>RegisterView: Return Validation Error (if invalid)
    RegisterView->>AuthService: create_user(email, password)
    AuthService->>Database: Hash password & store user
    Database-->>AuthService: User Object
    AuthService-->>RegisterView: User Object
    RegisterView-->>Client: 201 Created (success, message, data)
```

## Login & Token Issuance

Users authenticate using their email and password. Upon successful verification, the system issues two tokens:
1. **Access Token** (Short-lived, e.g., 15 minutes) - Used to access protected API endpoints.
2. **Refresh Token** (Long-lived, e.g., 24 hours) - Used to securely request a new Access Token.

```mermaid
sequenceDiagram
    participant Client
    participant LoginView
    participant LoginSerializer
    participant AuthService
    participant Database

    Client->>LoginView: POST /api/auth/login/ (email, password)
    LoginView->>LoginSerializer: Validate & authenticate
    LoginSerializer->>Database: Check credentials
    Database-->>LoginSerializer: User Object
    LoginSerializer-->>LoginView: Validated user
    LoginView->>AuthService: generate_tokens_for_user(user)
    AuthService-->>LoginView: {access, refresh}
    LoginView-->>Client: 200 OK (access, refresh)
```

## Token Refresh Lifecycle

Access tokens expire quickly to minimize security risks if intercepted. When an access token expires, the client must use the refresh token to obtain a new pair.

We enforce **Token Rotation** and **Blacklisting**. This means a refresh token is strictly single-use.

```mermaid
sequenceDiagram
    participant Client
    participant TokenRefreshView
    participant SimpleJWT
    participant Database (Blacklist)

    Client->>TokenRefreshView: POST /api/auth/refresh/ (refresh_token)
    TokenRefreshView->>SimpleJWT: Verify refresh_token
    SimpleJWT->>Database (Blacklist): Check if token is blacklisted
    Database (Blacklist)-->>SimpleJWT: Not blacklisted
    SimpleJWT->>SimpleJWT: Generate NEW access & refresh tokens
    SimpleJWT->>Database (Blacklist): Add OLD refresh_token to blacklist
    SimpleJWT-->>TokenRefreshView: {new_access, new_refresh}
    TokenRefreshView-->>Client: 200 OK (new_access, new_refresh)
```
