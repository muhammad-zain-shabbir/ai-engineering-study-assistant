# Safety, privacy and deployment

## Handling sensitive data
Personal information, such as names, phone numbers, and health details, needs extra care. Collect only what you need, limit who can see it, keep it out of logs and screenshots where possible, and encrypt it when stored or sent. Some fields have specific laws, for example HIPAA in the United States for patient health information. Even if you are not an expert in compliance, you should know that these rules exist and ask before handling such data.

## Secrets and API keys
An API key works like a password for a service, and anyone who has it can use your account. Never put keys in your code or upload them to GitHub. Store them in environment variables or a secrets manager, add files like .env to .gitignore, and rotate a key immediately if it is exposed. Use separate keys for testing and production, and set spending limits when the provider allows it.

## Monitoring and logging
After release, you need to see how the system behaves. Log questions, retrieved sources, answers, response times, and errors, while taking care to protect private data. Review failed or low-confidence cases regularly and add them to your test set. Set alerts for sudden increases in errors or delays. Monitoring turns a demo into something dependable.

## Cost and rate limits
Language model providers charge by tokens and limit how many requests you can send. Long prompts, many retrieved chunks, and repeated calls raise the cost. Keep prompts lean, cache repeated answers when it is safe, and handle rate limit errors by waiting and retrying. Free tiers are useful for learning but may have strict limits and different terms, so check them before sharing a public demo.

## Deployment basics
Deploying means making your app available to others. For small demos, services such as Hugging Face Spaces can host a Gradio app. For larger projects, you might package the app in a container (for example with Docker) so it runs the same way everywhere. Keep configuration in environment variables, list dependencies in requirements.txt, write a clear README, and test the app from a fresh install before sharing it.
