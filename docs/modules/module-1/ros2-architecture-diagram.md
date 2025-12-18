```mermaid
graph TB
    subgraph "Python AI Agent"
        A[Python Agent Node]
        B[rclpy Library]
        C[AI Logic & Decision Making]
    end

    subgraph "ROS 2 Middleware"
        D[DDS Communication Layer]
        E[Topic Management]
        F[Service Management]
    end

    subgraph "Robot Controller"
        G[Robot Node]
        H[Hardware Interface]
        I[Actuator Commands]
    end

    A --> B
    B --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I

    style A fill:#e1f5fe
    style G fill:#f3e5f5
    style D fill:#e8f5e8
```