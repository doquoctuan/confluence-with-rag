# Confluence RAG Application Architecture

## 1. System Overview

This document outlines the architecture for an internal tool that enables semantic search across Confluence documents using Retrieval Augmented Generation (RAG) principles. The application retrieves relevant context from Confluence documents and uses OpenAI's models to generate accurate responses.

## 2. Architecture Components

### 2.1 Data Ingestion Pipeline

```
Confluence API → Data Processor → Vector Embeddings → PostgreSQL
```

- **Confluence API Client**: Authenticates and extracts content from Confluence
- **Data Processor**: Cleans, splits, and preprocesses documents into chunks
- **Vector Embedding Service**: Uses Sentence Transformers to create embeddings
- **Document Store**: Stores raw text, metadata, and embeddings in PostgreSQL

### 2.2 Retrieval System

```
User Query → Query Embedding → Vector Search → Retrieved Context
```

- **Query Processor**: Preprocesses and embeds user queries
- **Vector Search Engine**: Uses PostgreSQL's pgvector extension to find similar documents
- **Context Assembly**: Combines and ranks retrieved documents

### 2.3 Generation Layer

```
Retrieved Context + User Query → OpenAI API → Generated Response
```

- **Context Injector**: Formats retrieved documents with user query
- **OpenAI Client**: Manages API calls to OpenAI
- **Response Formatter**: Structures and enhances the response

### 2.4 Frontend Application

```
NextJS → API Layer → Authentication → User Interface
```

- **UI Components**: Search bar, filters, results display
- **API Layer**: RESTful endpoints for search and generation
- **Authentication**: SSO integration with your company identity system

#### Architecture Flowchart

``` mermaid
flowchart TD
    subgraph "Data Ingestion Pipeline"
        ConfluenceAPI[Confluence API] --> DataProcessor[Data Processor]
        DataProcessor --> EmbeddingModel[Sentence Transformers]
        EmbeddingModel --> PostgreSQL[(PostgreSQL with pgvector)]
    end

    subgraph "Retrieval System"
        UserQuery[User Query] --> QueryEmbed[Query Embedding]
        QueryEmbed --> VectorSearch[Vector Search]
        VectorSearch --> RetrievedContext[Retrieved Context]
        PostgreSQL -.-> VectorSearch
    end

    subgraph "Generation Layer"
        RetrievedContext --> ContextInjector[Context + Query]
        UserQuery -.-> ContextInjector
        ContextInjector --> OpenAI[OpenAI API]
        OpenAI --> Response[Generated Response]
    end

    subgraph "Frontend"
        NextJS[NextJS Frontend]
        Response --> NextJS
        NextJS -.-> UserQuery
    end

    classDef ingestion fill:#e6f7ff,stroke:#1890ff,stroke-width:2px
    classDef retrieval fill:#f6ffed,stroke:#52c41a,stroke-width:2px
    classDef generation fill:#fff7e6,stroke:#fa8c16,stroke-width:2px
    classDef frontend fill:#f9f0ff,stroke:#722ed1,stroke-width:2px
    classDef database fill:#e6f7ff,stroke:#1890ff,stroke-width:3px

    class ConfluenceAPI,DataProcessor,EmbeddingModel ingestion
    class UserQuery,QueryEmbed,VectorSearch,RetrievedContext retrieval
    class ContextInjector,OpenAI,Response generation
    class NextJS frontend
    class PostgreSQL database
```

## Component Diagram

``` mermaid
flowchart TB
    User((User)) -->|Queries| Frontend
    
    subgraph "System Components"
        Frontend[NextJS Frontend] -->|API Requests| Gateway
        Gateway[API Gateway] -->|Routes Requests| RetrieverEngine
        
        Confluence[(Confluence)] -->|Content| DataPipeline
        DataPipeline[Data Ingestion Pipeline] -->|Processes & Embeds| Database
        
        Database[(PostgreSQL/pgvector)] -->|Vectors & Documents| RetrieverEngine
        RetrieverEngine[Retrieval Engine] -->|Relevant Context| Generator
        
        Generator[Generation Service] -->|Uses OpenAI API| Response((Response))
        Response -->|Returns to| Gateway
        Gateway -->|Delivers| Frontend
    end
    
    classDef source fill:#d9f7be,stroke:#52c41a,stroke-width:2px
    classDef processing fill:#fff2e8,stroke:#fa541c,stroke-width:2px
    classDef storage fill:#e6f7ff,stroke:#1890ff,stroke-width:3px
    classDef retrieval fill:#fff7e6,stroke:#fa8c16,stroke-width:2px
    classDef generation fill:#f9f0ff,stroke:#722ed1,stroke-width:2px
    classDef gateway fill:#f0f5ff,stroke:#2f54eb,stroke-width:2px
    classDef frontend fill:#e6fffb,stroke:#13c2c2,stroke-width:2px
    classDef external fill:#f0f0f0,stroke:#333333,stroke-width:1px
    
    class Confluence source
    class DataPipeline processing
    class Database storage
    class RetrieverEngine retrieval
    class Generator generation
    class Gateway gateway
    class Frontend frontend
    class User,Response external
```

## Sequence Diagram

``` mermaid
sequenceDiagram
    participant User
    participant Frontend as NextJS Frontend
    participant Gateway as API Gateway
    participant Retriever as Retrieval Engine
    participant DB as PostgreSQL/pgvector
    participant Generator as OpenAI Generator
    
    User->>Frontend: Submit query
    Frontend->>Gateway: Forward query request
    Gateway->>Retriever: Process query
    Retriever->>Retriever: Embed query
    Retriever->>DB: Search for similar vectors
    DB->>Retriever: Return relevant documents
    Retriever->>Generator: Send query + context
    Generator->>Generator: Generate response with OpenAI
    Generator->>Gateway: Return generated response
    Gateway->>Frontend: Forward response
    Frontend->>User: Display response with sources
    
    Note over DB: Stores document content<br/>and vector embeddings
    Note over Retriever,Generator: Semantic search with<br/>vector similarity
```