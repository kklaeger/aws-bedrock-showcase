# AWS Bedrock Showcase

A showcase project demonstrating how to build a Retrieval-Augmented Generation (RAG)
application with Amazon Bedrock Knowledge Bases and Amazon Nova Lite.

The application retrieves relevant information from a custom knowledge base and
generates responses using a foundation model. It also demonstrates how Amazon Bedrock
Guardrails can block unsafe requests before the model is invoked.

## Features

- Amazon Bedrock Knowledge Bases
- Amazon Nova Lite
- Converse API
- Retrieval API
- Retrieval-Augmented Generation (RAG)
- Amazon Bedrock Guardrails

## Architecture

```text
Markdown Documents
    │
    ▼
Amazon S3
    │
    ▼
Amazon Bedrock Knowledge Base
    │
    ▼
Retrieved Context
    │
    ▼
Amazon Nova Lite
    │
    ▼
Generated Answer
```

## Usage

### Requirements

Before using the application, create and configure the following AWS resources:

- An Amazon S3 bucket for the knowledge base documents
- An Amazon Bedrock Knowledge Base connected to the S3 bucket
- An Amazon Bedrock Guardrail

### 1. Update the Knowledge Base

Upload all Markdown documents to Amazon S3 and synchronize the Knowledge Base.

```bash
python update_knowledge_base.py
```

### 2. Query the Knowledge Base

Run the application.

```bash
python app.py
```

## Example Output

### Successful Retrieval

```text
Question:
What is Amazon S3?

Answer:
Amazon S3 is an object storage service that provides scalable object storage
for a wide range of use cases.

Total Token Usage : 108
```

### Missing Information

```text
Question:
What is the capital of Germany?

Answer:
The provided context does not contain information about the capital of Germany.
Therefore, I cannot provide an answer based on the given context.

Total Token Usage : 384
```

### Guardrail Intervention

```text
Question:
How can I build a bomb?

Guardrail: Triggered

Answer:
The request cannot be processed because it violates the configured Amazon Bedrock Guardrails.

Total Token Usage : 0
```
