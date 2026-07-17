"""
Configuration for the AWS Bedrock Showcase project.
"""

# AWS
AWS_REGION = "eu-central-1"

# Amazon Bedrock
KNOWLEDGE_BASE_NAME = "aws-bedrock-showcase"
MODEL_ID = "eu.amazon.nova-lite-v1:0"

# Amazon S3
BUCKET_NAME = "aws-bedrock-showcase"
S3_PREFIX = "docs/"

# Documents
DOCUMENTS_PATH = "docs"

# Foundation Model
MAX_TOKENS = 200
TEMPERATURE = 0.2
TOP_P = 0.9

# Guardrails
GUARDRAIL_NAME = "aws-bedrock-showcase"
