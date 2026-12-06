# Day 1: Core Proxy and Streaming

## Core AI & Systems Mental Models

### 1. Core AI & Systems Mental Models

#### AI Inference
- **Model Selection**: The `Settings` class in `config.py` defines the primary and fallback models. The `ChatCompletionRequest` schema in `schemas.py` allows for specifying the model to use.
- **Streaming**: The `ProviderClient` in `ollama_client.py` supports streaming responses, which is implemented via the `StreamingResponse` in `main.py`. This allows for efficient handling of large or continuous data streams without buffering the entire response in memory.

#### Distributed Systems
- **Asynchronous Context Management**: The `lifespan` function in `main.py` ensures that the `ProviderClient` is properly closed after the application context is destroyed, preventing resource leaks.
- **HTTP Client**: The `ProviderClient` uses an `httpx.AsyncClient` to make HTTP requests, which is designed for asynchronous operations and can handle multiple concurrent requests efficiently.

#### Security
- **Authentication**: The `x_tenant_id` header in `main.py` is used to identify the tenant or user, which can be used for authentication and authorization.
- **Error Handling**: The `HTTPException` in `main.py` is used to handle errors from the upstream provider, ensuring that the client can gracefully handle failures and provide meaningful error messages.

## Code-to-Architecture Mapping

### 1. Core AI & Systems Mental Models

#### AI Inference
- **Model Selection**: The `Settings` class in `config.py` defines the primary and fallback models. The `ChatCompletionRequest` schema in `schemas.py` allows for specifying the model to use.
- **Streaming**: The `ProviderClient` in `ollama_client.py` supports streaming responses, which is implemented via the `StreamingResponse` in `main.py`. This allows for efficient handling of large or continuous data streams without buffering the entire response in memory.

#### Distributed Systems
- **Asynchronous Context Management**: The `lifespan` function in `main.py` ensures that the `ProviderClient` is properly closed after the application context is destroyed, preventing resource leaks.
- **HTTP Client**: The `ProviderClient` uses an `httpx.AsyncClient` to make HTTP requests, which is designed for asynchronous operations and can handle multiple concurrent requests efficiently.

#### Security
- **Authentication**: The `x_tenant_id` header in `main.py` is used to identify the tenant or user, which can be used for authentication and authorization.
- **Error Handling**: The `HTTPException` in `main.py` is used to handle errors from the upstream provider, ensuring that the client can gracefully handle failures and provide meaningful error messages.

## Trade-offs & Failure Modes

### 1. Core AI & Systems Mental Models

#### AI Inference
- **Model Selection**: The model selection is hardcoded in the `Settings` class. This can be improved by allowing the model to be specified via environment variables or a configuration file.
- **Streaming**: The streaming implementation in `ProviderClient` is based on `httpx.AsyncClient`. While this is efficient, it may not be suitable for all use cases, such as very high-throughput scenarios where the client might need to handle more complex streaming patterns.

#### Distributed Systems
- **Asynchronous Context Management**: The `lifespan` function in `main.py` ensures that the `ProviderClient` is properly closed after the application context is destroyed, preventing resource leaks. However, this can be improved by using a more robust context manager or a library like `starlette` for better integration with FastAPI.
- **HTTP Client**: The `ProviderClient` uses an `httpx.AsyncClient` to make HTTP requests, which is designed for asynchronous operations and can handle multiple concurrent requests efficiently. However, this can lead to issues if the client is not properly managed, such as resource leaks or unexpected behavior.

#### Security
- **Authentication**: The `x_tenant_id` header in `main.py` is used to identify the tenant or user, which can be used for authentication and authorization. However, this can be improved by using a more secure authentication mechanism, such as OAuth or JWT tokens.
- **Error Handling**: The `HTTPException` in `main.py` is used to handle errors from the upstream provider, ensuring that the client can gracefully handle failures and provide meaningful error messages. However, this can be improved by providing more detailed error information, such as the exact error message from the upstream provider.

## 3 Principal Interview Questions & Concise Answers

### 1. Core AI & Systems Mental Models

#### AI Inference
- **Question**: How do you handle model selection and fallback in your system?
- **Answer**: In our system, the primary and fallback models are defined in the `Settings` class. The `ChatCompletionRequest` schema allows for specifying the model to use. If no model is specified, the primary model is used. If the primary model fails, the fallback model is used. This ensures that the system can gracefully handle failures and provide a fallback option.

#### Distributed Systems
- **Question**: How do you ensure that the `ProviderClient` is properly closed after the application context is destroyed?
- **Answer**: The `lifespan` function in `main.py` ensures that the `ProviderClient` is properly closed after the application context is destroyed. This is done by calling the `close` method on the `ProviderClient` instance. This prevents resource leaks and ensures that the client is properly cleaned up.

#### Security
- **Question**: How do you handle authentication and authorization in your system?
- **Answer**: The `x_tenant_id` header in `main.py` is used to identify the tenant or user, which can be used for authentication and authorization. This header is passed to the upstream provider and can be used to ensure that the client is only allowed to access resources that it is authorized to access.
