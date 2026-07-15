from __future__ import annotations

import boto3
import json

REGION = "eu-central-1"
MODEL_ID = "eu.amazon.nova-lite-v1:0"

client = boto3.client(
    "bedrock-runtime",
    region_name=REGION,
)

prompt = "Explain Amazon Bedrock in one sentence."

body = {
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "text": prompt
                }
            ]
        }
    ]
}

response = client.invoke_model(
    modelId=MODEL_ID,
    body=json.dumps(body),
)

response_body = json.loads(response["body"].read())

print(response_body["output"]["message"]["content"][0]["text"])
usage = response_body["usage"]

print(f"Input tokens:  {usage['inputTokens']}")
print(f"Output tokens: {usage['outputTokens']}")
print(f"Total tokens:  {usage['totalTokens']}")